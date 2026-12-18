# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `cookie_jar.test.ts`, the acceptance suite the task owner approved before any code was written (ts35a0210adae5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| CookieJar.cookieHeader > Path=/ çerezi her yola gider | passed |
| CookieJar.cookieHeader > Path=/a çerezi /ab isteğine gitmez, /a ve /a/b isteklerine gider | passed |
| CookieJar.cookieHeader > Path=/a/ çerezi /a/b isteğine gider, /ab isteğine gitmez | passed |
| CookieJar.cookieHeader > cookieHeader birden fazla çerezi ad=değer olarak "; " ile birleştirir | passed |
| CookieJar.cookieHeader > daha uzun yollu çerez önce gelir | passed |
| CookieJar.cookieHeader > eşit yol uzunluğunda önce oluşturulan çerez önce gelir | passed |
| CookieJar.cookieHeader > gönderilecek çerez yoksa cookieHeader boş string döner | passed |
| CookieJar.setCookie > / ile başlamayan istek yolunda varsayılan yol /dur | passed |
| CookieJar.setCookie > Domain host alanına eşitse setCookie true döner ve çerez saklanır | passed |
| CookieJar.setCookie > Domain ne alanın kendisi ne de alt alanı olmayan host için false döner ve hiçbir şey saklanmaz | passed |
| CookieJar.setCookie > Domain yoksa çerez yalnız tam bu host a gider | passed |
| CookieJar.setCookie > Domain çerezi alan adının alt alanlarına da gider | passed |
| CookieJar.setCookie > Domain çerezi example.com.evil.com gibi alan adına eşit olmayan hostlara gitmez | passed |
| CookieJar.setCookie > Max-Age > 0 ile setCookie true döner | passed |
| CookieJar.setCookie > Max-Age > 0 çerez now+maxAge anında geçersiz olur; bir saniye önce hâlâ geçerlidir | passed |
| CookieJar.setCookie > Max-Age ≤ 0 eşleşen çerezi siler ve false döner (0 ve negatif) | passed |
| CookieJar.setCookie > Path niteliği varsa varsayılan yolun yerine kullanılır | passed |
| CookieJar.setCookie > Path yoksa varsayılan yol istek yolunun son / işaretinden öncesidir (/shop/cart için /shop) | passed |
| CookieJar.setCookie > Secure olmayan çerez secure=false istekte de gider | passed |
| CookieJar.setCookie > Secure çerez yalnız secure=true isteklerde gider | passed |
| CookieJar.setCookie > aynı ad farklı yolda ayrı çerez olarak saklanır | passed |
| CookieJar.setCookie > aynı ad, alan ve yol üçlüsü değiştirilir: sonra yalnız yeni değer döner | passed |
| CookieJar.setCookie > değiştirilen çerez ilk oluşturulma sırasını korur | passed |
| CookieJar.setCookie > setCookie geçersiz başlıkta CookieError fırlatır | passed |
| CookieJar.setCookie > tek bölümlü istek yolunda (/cart) varsayılan yol /dur | passed |
| parseSetCookie > = işareti olmayan ilk parça CookieError fırlatır | passed |
| parseSetCookie > Domain baştaki noktayı atar ve küçük harfe çevirir | passed |
| parseSetCookie > Domain boş değerliyse yok sayılır (domain null) | passed |
| parseSetCookie > Domain yalnız nokta ise yok sayılır (domain null) | passed |
| parseSetCookie > Max-Age rakam içermiyorsa veya başka karakter içeriyorsa yok sayılır | passed |
| parseSetCookie > Max-Age yalnız isteğe bağlı eksi ve rakamlardan oluşuyorsa sayıdır | passed |
| parseSetCookie > Path / ile başlamıyorsa yok sayılır, / ile başlıyorsa değeri alınır | passed |
| parseSetCookie > bilinmeyen öznitelikler yok sayılır | passed |
| parseSetCookie > boş ad içeren ilk parça CookieError fırlatır | passed |
| parseSetCookie > değer, ad=değer parçasında ilk = işaretinden sonrasıdır | passed |
| parseSetCookie > ilk parça ad=değer olarak ayrılır; öznitelik alanları varsayılan değerlerdedir | passed |
| parseSetCookie > parçalar kırpılır: boşluklu ad ve Secure bayrağı doğru okunur | passed |
| parseSetCookie > öznitelik adları büyük/küçük harf duyarsızdır | passed |
