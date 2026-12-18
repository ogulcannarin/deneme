// Written by the delivery server. In the sandbox this file held each test run's URLs; here they come from
// the environment. Set them before running the tests (e.g. against docker run postgres / rabbitmq).
export const AMQP_URL: string = process.env.AMQP_URL ?? '';
export const DATABASE_URL: string = process.env.DATABASE_URL ?? '';
