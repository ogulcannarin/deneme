# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `ring_buffer.test.ts`, the acceptance suite the task owner approved before any code was written (ts3f101cd8ae64).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| RingBuffer oluşturma > capacity -1 ile oluşturulunca RangeError fırlatır | passed |
| RingBuffer oluşturma > capacity 0 ile oluşturulunca RangeError fırlatır | passed |
| RingBuffer oluşturma > capacity 0.5 ile oluşturulunca (1 den küçük) RangeError fırlatır | passed |
| RingBuffer oluşturma > capacity 1 kabul edilir ve yeni tampon size 0 verir | passed |
| RingBuffer size ve toArray > capacity 1 ile her push önceki öğeyi atar | passed |
| RingBuffer size ve toArray > kapasite dolmadan itilen öğeler eskiden yeniye sırasıyla döner | passed |
| RingBuffer size ve toArray > kapasite doluyken push en eski öğeyi atar ve en yeni öğeleri eskiden yeniye döndürür | passed |
| RingBuffer size ve toArray > kapasite kadar öğe itildiğinde hepsi tutulur, bir sonraki push en eskiyi atar | passed |
| RingBuffer size ve toArray > push bir öğe ekler; toArray onu içerir ve size 1 olur | passed |
| RingBuffer size ve toArray > size her push ile artar ve kapasitede durur | passed |
| RingBuffer size ve toArray > toArray her çağrıda yeni bir dizi döndürür; dönen diziyi değiştirmek tamponu değiştirmez | passed |
| RingBuffer size ve toArray > yeni tampon boşken toArray boş dizi döndürür | passed |
| RingBuffer size ve toArray > çok sayıda push sonrası kapasite 3 olan tamponun size değeri 3 kalır | passed |
