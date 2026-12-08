'''FastAPI HTTP layer for the clinic appointment service.

Routes call only ClinicService. Domain exceptions are mapped to HTTP status
codes here: unknown identifiers give 404, conflicts give 409 and invalid input
or business-rule violations give 422.
'''

import datetime
from typing import Any, Callable, Optional

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from clinic_service import (
    ClinicService,
    ConflictError,
    NotFoundError,
    ValidationError,
)


class DoctorCreate(BaseModel):
    '''Request body for registering a doctor.'''

    name: str


class PatientCreate(BaseModel):
    '''Request body for registering a patient.'''

    name: str


class IntervalIn(BaseModel):
    '''One working interval given as HH:MM or HH:MM:SS strings.'''

    start: str
    end: str


class WorkingHoursIn(BaseModel):
    '''Request body that replaces the working intervals of one weekday.'''

    intervals: list[IntervalIn]


class AppointmentCreate(BaseModel):
    '''Request body for booking an appointment.'''

    doctor_id: int
    patient_id: int
    starts_at: str


def create_app(
    db_path: Any,
    *,
    clock: Optional[Callable[[], datetime.datetime]] = None,
) -> FastAPI:
    '''Build the FastAPI application backed by the SQLite file at db_path.

    db_path may also be an existing ClinicService instance. clock is an optional
    zero-argument callable returning the current naive local datetime.
    '''
    if isinstance(db_path, ClinicService):
        service = db_path
    else:
        service = ClinicService(db_path, clock=clock)

    app = FastAPI(
        title='Clinic Appointment API',
        version='1.0.0',
        description='Doctor, patient, working-hours and appointment management.',
    )

    async def _handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
        '''Map NotFoundError to HTTP 404 with the message in the detail field.'''
        return JSONResponse(status_code=404, content={'detail': str(exc)})

    async def _handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
        '''Map ConflictError to HTTP 409 with the message in the detail field.'''
        return JSONResponse(status_code=409, content={'detail': str(exc)})

    async def _handle_validation(request: Request, exc: ValidationError) -> JSONResponse:
        '''Map ValidationError to HTTP 422 with the message in the detail field.'''
        return JSONResponse(status_code=422, content={'detail': str(exc)})

    app.add_exception_handler(NotFoundError, _handle_not_found)
    app.add_exception_handler(ConflictError, _handle_conflict)
    app.add_exception_handler(ValidationError, _handle_validation)

    @app.post('/doctors', status_code=201, tags=['doctors'])
    def create_doctor(body: DoctorCreate) -> Any:
        '''Register a doctor.'''
        return service.register_doctor(body.name)

    @app.get('/doctors', tags=['doctors'])
    def list_doctors() -> Any:
        '''List registered doctors.'''
        return service.list_doctors()

    @app.get('/doctors/{doctor_id}', tags=['doctors'])
    def get_doctor(doctor_id: int) -> Any:
        '''Return one doctor with weekly working hours.'''
        return service.get_doctor(doctor_id)

    @app.put('/doctors/{doctor_id}/working-hours/{weekday}', tags=['doctors'])
    def set_working_hours(doctor_id: int, weekday: int, body: WorkingHoursIn) -> Any:
        '''Replace the working intervals of one weekday (0 = Monday, 6 = Sunday).'''
        intervals = [(item.start, item.end) for item in body.intervals]
        return service.set_working_hours(doctor_id, weekday, intervals)

    @app.get('/doctors/{doctor_id}/free-slots', tags=['appointments'])
    def free_slots(
        doctor_id: int,
        day: str = Query(..., alias='date', description='Day in YYYY-MM-DD format'),
    ) -> Any:
        '''List bookable 30-minute start times of a doctor on a day.'''
        slots = service.free_slots(doctor_id, day)
        return [slot.isoformat() for slot in slots]

    @app.post('/patients', status_code=201, tags=['patients'])
    def create_patient(body: PatientCreate) -> Any:
        '''Register a patient.'''
        return service.register_patient(body.name)

    @app.get('/patients', tags=['patients'])
    def list_patients() -> Any:
        '''List registered patients.'''
        return service.list_patients()

    @app.get('/patients/{patient_id}', tags=['patients'])
    def get_patient(patient_id: int) -> Any:
        '''Return one patient.'''
        return service.get_patient(patient_id)

    @app.get('/patients/{patient_id}/appointments', tags=['appointments'])
    def patient_appointments(patient_id: int) -> Any:
        '''Return past and upcoming appointments of a patient.'''
        return service.patient_appointments(patient_id)

    @app.post('/appointments', status_code=201, tags=['appointments'])
    def book_appointment(body: AppointmentCreate) -> Any:
        '''Book a 30-minute appointment. starts_at is a naive local ISO 8601 datetime.'''
        return service.book(body.doctor_id, body.patient_id, body.starts_at)

    @app.post('/appointments/{appointment_id}/cancel', tags=['appointments'])
    def cancel_appointment(appointment_id: int) -> Any:
        '''Cancel an appointment; the slot becomes bookable again.'''
        return service.cancel(appointment_id)

    return app
