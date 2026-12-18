# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_job_queue.test.ts`, the acceptance suite the task owner approved before any code was written (ts359641ae1b01).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| r8 job queue > Job arayüzü id ve payload alanlarını taşır; payload ğüş gibi karakterlerle aynen iletilir | passed |
| r8 job queue > enqueue edilen mesaj kalıcı (persistent, deliveryMode 2) olarak yazılır | passed |
| r8 job queue > enqueue ve stop, startWorker Promise<void> döndürür (çözülünce değer undefined) | passed |
| r8 job queue > handler başarıyla tamamladığı her iş tam olarak bir kez işlenir ve tekrar teslim edilmez | passed |
| r8 job queue > handler hata fırlatırsa iş tekrar teslim edilir ve başarısız iş bekleyen sonraki işlerden önce yeniden iş | passed |
| r8 job queue > handler iki kez hata verirse iş başarılı olana kadar her seferinde tekrar teslim edilir | passed |
| r8 job queue > hiçbir işçi çalışmıyorken eklenen iş kaybolmaz ve aynı kuyruk adıyla başka bir örnekteki işçi onu alır | passed |
| r8 job queue > işçi işleri birer birer işler: handler çalışırken en fazla bir iş aktif olur ve beş iş de işlenir | passed |
| r8 job queue > işçi işleri kuyruğa eklenme sırasıyla işler (j1..j5 sırası) | passed |
| r8 job queue > kuyruk kalıcı (durable) olarak tanımlanır: enqueue sonrası durable değeri false olan bir assertQueue redd | passed |
| r8 job queue > stop() sonrası aynı örneğe enqueue çağrısı bir Error ile reddedilir | passed |
| r8 job queue > stop() sonrası reddedilen iş saklanmaz; sonradan eklenen işler sırayla başka bir örnekteki işçiye ulaşır | passed |
