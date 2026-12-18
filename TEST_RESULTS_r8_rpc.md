# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_rpc.test.ts`, the acceptance suite the task owner approved before any code was written (ts7c82144b8615).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| RPC sunucu ve istemci > RpcClient.connect() ve RpcClient.close() çözümlenir ve undefined değer döner | passed |
| RPC sunucu ve istemci > RpcRemoteError bir Error sınıfıdır | passed |
| RPC sunucu ve istemci > RpcServer.stop() çözümlenir ve undefined değer döner | passed |
| RPC sunucu ve istemci > RpcTimeoutError bir Error sınıfıdır | passed |
| RPC sunucu ve istemci > aynı istemciden 5 eşzamanlı çağrı her biri kendi cevabını alır | passed |
| RPC sunucu ve istemci > aynı istemciden aynı anda yapılan çağrılar cevap sırası farklı olsa da kendi cevabını alır | passed |
| RPC sunucu ve istemci > aynı sunucuya bağlı iki istemci birbirinin cevabını almaz | passed |
| RPC sunucu ve istemci > call handler a gönderilen istek metnini iletir ve handler cevabını döndürür | passed |
| RPC sunucu ve istemci > handler hata fırlatırsa call hata mesajını içeren RpcRemoteError ile reddedilir | passed |
| RPC sunucu ve istemci > handler hatası RpcTimeoutError olarak gelmez | passed |
| RPC sunucu ve istemci > start sonrası istemci çağrısı sunucunun cevabını alır ve kuyruk start ile oluşturulur | passed |
| RPC sunucu ve istemci > stop sonrası aynı kuyruğa gelen çağrı RpcTimeoutError ile reddedilir | passed |
| RPC sunucu ve istemci > sunucu yokken timeoutMs içinde cevap gelmezse call RpcTimeoutError ile reddedilir | passed |
