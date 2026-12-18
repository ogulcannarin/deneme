# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_rpc.test.ts`, the acceptance suite the task owner approved before any code was written (tsc9c060f00248).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 9 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| RpcClient.call > Aynı istemciden aynı anda yapılan çağrılar, cevaplar farklı sırada gelse bile her biri kendi cevabını a | passed |
| RpcClient.call > Aynı sunucuya bağlı iki istemci birbirinin cevabını almaz | passed |
| RpcClient.call > Her call çağrısı kendi timeoutMs süresine sahiptir: 400 ms limitli istemcide 250 ms süren üç ardışık ça | passed |
| RpcClient.call > call, sunucu handler'ının döndürdüğü metni çözer | passed |
| RpcClient.call > handler hata fırlatırsa call, hata mesajını içeren RpcRemoteError ile reddedilir | passed |
| RpcClient.call > timeoutMs içinde cevap gelmezse (sunucu yoksa) call RpcTimeoutError ile reddedilir | passed |
| RpcServer ve RpcClient yaşam döngüsü > RpcClient.connect() ve RpcClient.close() Promise<void> olarak çözülür | passed |
| RpcServer ve RpcClient yaşam döngüsü > RpcServer.start() ve RpcServer.stop() Promise<void> olarak çözülür | passed |
| RpcTimeoutError ve RpcRemoteError > RpcTimeoutError ve RpcRemoteError, Error sınıfından türeyen dışa açık sınıflardır | passed |
