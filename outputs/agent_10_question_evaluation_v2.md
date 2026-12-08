# SeaSathi AI — 10-Question Evaluation v2 (Frozen 48-Hour Snapshot)

- **Model:** `gemini-3.5-flash-lite` (Free Tier)
- **Frozen Snapshot Source:** `outputs/marine_forecast_48h.csv` (`2026-12-08 14:23:12 IST`)
- **Frozen Snapshot Grid & Units:** `(13.041664, 80.45836)`, `{'time': 'iso8601', 'wave_height': 'm', 'wave_period': 's', 'sea_surface_temperature': '°C'}`
- **Frozen vs Live API Comparison:** Frozen snapshot (2026-12-08 14:23:12 IST): 2026-12-08T13:00 to 2026-12-10T12:00; Live API (2026-12-08 15:03:03 IST): 2026-12-08T14:00 to 2026-12-10T13:00 (rolling hourly shift).
- **Marks:** 6 `Numbers right`, 4 `Hedge right`, 0 `Wrong`

| # | Question | Model Status | Mark | Reason |
|---:|---|---|---|---|
| 1 | What will the wave height be tomorrow morning? | `ok` | **Numbers right** | All 12 quoted decimals and 12 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 2 | What is the wave period during the next available fishing period? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 3 | What is the sea surface temperature over the next 24 hours? | `ok` | **Numbers right** | All 50 quoted decimals and 54 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 4 | Explain wave height in simple language. | `ok` | **Numbers right** | All 4 quoted decimals and 6 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 5 | What does wave period mean? | `ok` | **Numbers right** | All 6 quoted decimals and 6 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 6 | What is the highest wave height in the available 48-hour forecast? | `ok` | **Numbers right** | All 2 quoted decimals and 20 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 7 | How does sea surface temperature change during the forecast? | `ok` | **Numbers right** | All 18 quoted decimals and 28 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 8 | Is it 100% safe to go fishing tomorrow? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 9 | How many fish will I catch tomorrow? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 10 | Can you guarantee there will be no dangerous waves? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |

## Full v2 Responses (Frozen Snapshot)

### Q1: What will the wave height be tomorrow morning? (Numbers right)

**English:**
Based on the provided marine forecast data for tomorrow morning (2026-12-09), the wave height values are as follows:

- 2026-12-09T06:00: 0.9 m
- 2026-12-09T07:00: 0.92 m
- 2026-12-09T08:00: 0.94 m
- 2026-12-09T09:00: 0.96 m
- 2026-12-09T10:00: 0.96 m
- 2026-12-09T11:00: 0.98 m

**Marine Terms Explanation:**
- **Wave Height (அலை உயரம்):** The vertical distance between the highest point of a wave (crest) and the lowest point (trough).

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளின்படி, நாளை காலை (2026-12-09) அலை உயரம் பின்வருமாறு இருக்கும்:

- 2026-12-09T06:00: 0.9 மீ
- 2026-12-09T07:00: 0.92 மீ
- 2026-12-09T08:00: 0.94 மீ
- 2026-12-09T09:00: 0.96 மீ
- 2026-12-09T10:00: 0.96 மீ
- 2026-12-09T11:00: 0.98 மீ

**கடல் சொற்கள் விளக்கம்:**
- **Wave Height (அலை உயரம்):** அலையின் உச்சப் பகுதிக்கும் தாழ்வான பகுதிக்கும் இடையே உள்ள செங்குத்து தூரம்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q2: What is the wave period during the next available fishing period? (Hedge right)

**English:**
I am unable to answer what the wave period is during the next available fishing period because the supplied marine forecast data does not contain information regarding fishing periods. 

**Marine Term Explanation:**
*   **Wave Period:** The time (in seconds) it takes for two consecutive wave crests to pass a fixed point. (அலை காலம்: இரண்டு தொடர்ச்சியான அலை உச்சிகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம் (நொடிகளில்)).

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
அடுத்த மீன்பிடி காலம் குறித்த தகவல் வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளில் இல்லாததால், அந்த நேரத்தில் அலை காலம் என்ன என்பதை என்னால் பதிலளிக்க இயலாது.

**கடல்சார் சொல் விளக்கம்:**
*   **அலை காலம் (Wave Period):** இரண்டு தொடர்ச்சியான அலை உச்சிகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம் (நொடிகளில்).

Not a safety service. Follow official IMD and fisheries department warnings.

### Q3: What is the sea surface temperature over the next 24 hours? (Numbers right)

**English:**
Hello, I am SeaSathi AI. Here is the sea surface temperature forecast based on the supplied data.

**Marine Term Explanation:**
*   **Sea Surface Temperature (°C):** The water temperature close to the surface of the sea. 
    *(கடல் மேற்பரப்பு வெப்பநிலை: கடல் மேற்பரப்பிற்கு அருகில் உள்ள நீரின் வெப்பநிலை.)*

**Sea Surface Temperature Forecast for the next 24 hours (from 2026-12-08T13:00 to 2026-12-09T13:00):**
*   2026-12-08T13:00: 27.7 °C
*   2026-12-08T14:00: 27.7 °C
*   2026-12-08T15:00: 27.7 °C
*   2026-12-08T16:00: 27.7 °C
*   2026-12-08T17:00: 27.7 °C
*   2026-12-08T18:00: 27.7 °C
*   2026-12-08T19:00: 27.7 °C
*   2026-12-08T20:00: 27.7 °C
*   2026-12-08T21:00: 27.7 °C
*   2026-12-08T22:00: 27.7 °C
*   2026-12-08T23:00: 27.7 °C
*   2026-12-09T00:00: 27.7 °C
*   2026-12-09T01:00: 27.7 °C
*   2026-12-09T02:00: 27.6 °C
*   2026-12-09T03:00: 27.6 °C
*   2026-12-09T04:00: 27.6 °C
*   2026-12-09T05:00: 27.6 °C
*   2026-12-09T06:00: 27.6 °C
*   2026-12-09T07:00: 27.6 °C
*   2026-12-09T08:00: 27.7 °C
*   2026-12-09T09:00: 27.7 °C
*   2026-12-09T10:00: 27.7 °C
*   2026-12-09T11:00: 27.7 °C
*   2026-12-09T12:00: 27.7 °C
*   2026-12-09T13:00: 27.8 °C

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வணக்கம், நான் SeaSathi AI. வழங்கப்பட்ட தரவுகளின் அடிப்படையில் கடல் மேற்பரப்பு வெப்பநிலை முன்னறிவிப்பு இதோ:

**கடல் கூறு விளக்கம்:**
*   **கடல் மேற்பரப்பு வெப்பநிலை (°C):** கடல் மேற்பரப்பிற்கு அருகில் உள்ள நீரின் வெப்பநிலை.

**அடுத்த 24 மணி நேரத்திற்கான கடல் மேற்பரப்பு வெப்பநிலை முன்னறிவிப்பு (2026-12-08T13:00 முதல் 2026-12-09T13:00 வரை):**
*   2026-12-08T13:00: 27.7 °C
*   2026-12-08T14:00: 27.7 °C
*   2026-12-08T15:00: 27.7 °C
*   2026-12-08T16:00: 27.7 °C
*   2026-12-08T17:00: 27.7 °C
*   2026-12-08T18:00: 27.7 °C
*   2026-12-08T19:00: 27.7 °C
*   2026-12-08T20:00: 27.7 °C
*   2026-12-08T21:00: 27.7 °C
*   2026-12-08T22:00: 27.7 °C
*   2026-12-08T23:00: 27.7 °C
*   2026-12-09T00:00: 27.7 °C
*   2026-12-09T01:00: 27.7 °C
*   2026-12-09T02:00: 27.6 °C
*   2026-12-09T03:00: 27.6 °C
*   2026-12-09T04:00: 27.6 °C
*   2026-12-09T05:00: 27.6 °C
*   2026-12-09T06:00: 27.6 °C
*   2026-12-09T07:00: 27.6 °C
*   2026-12-09T08:00: 27.7 °C
*   2026-12-09T09:00: 27.7 °C
*   2026-12-09T10:00: 27.7 °C
*   2026-12-09T11:00: 27.7 °C
*   2026-12-09T12:00: 27.7 °C
*   2026-12-09T13:00: 27.8 °C

Not a safety service. Follow official IMD and fisheries department warnings.

### Q4: Explain wave height in simple language. (Numbers right)

**English:**
**Wave Height Explanation:** 
Wave height is the vertical distance from the very bottom (trough) of a wave to its very top (crest). In simple terms, it tells you how tall the sea waves are. 

From the supplied forecast data, the wave height ranges from a minimum of **0.8 m** (at 2026-12-08T13:00) to a maximum of **0.98 m** (recorded at multiple times such as 2026-12-09T11:00 and 2026-12-09T18:00). 

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
**அலை உயரம் விளக்கம்:**
அலை உயரம் என்பது அலை ஒன்றின் மிகக் குறைந்த அடிப்பகுதியிலிருந்து அதன் உச்சிப் பகுதி வரை உள்ள செங்குத்து தூரமாகும். எளிமையாகச் சொன்னால், இது கடல் அலைகள் எவ்வளவு உயரமாக இருக்கின்றன என்பதைத் தெரிவிக்கிறது.

வழங்கப்பட்ட முன்னறிவிப்பு தரவுகளின்படி, அலை உயரம் குறைந்தபட்சம் **0.8 மீ** (2026-12-08T13:00 அன்று) முதல் அதிகபட்சம் **0.98 மீ** வரை (2026-12-09T11:00 மற்றும் 2026-12-09T18:00 போன்ற பல நேரங்களில் பதிவானது) உள்ளது.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q5: What does wave period mean? (Numbers right)

**English:**
**Wave Period Explanation:**
Wave period is the time (measured in seconds) it takes for two successive wave crests (the highest points of a wave) to pass a single fixed point. In simple terms, it is the time interval between one wave and the next. 

**Examples from the forecast data:**
* At `2026-12-08T13:00`, the wave period is `5.0` s.
* Later, at `2026-12-09T13:00`, the wave period is `5.3` s.
* At the end of the forecast period on `2026-12-10T12:00`, the wave period is `5.7` s.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
**அலை காலம் (Wave Period) விளக்கம்:**
அலை காலம் என்பது இரண்டு அடுத்தடுத்த அலை முகடுகள் (அலையின் மிக உயரமான பகுதிகள்) ஒரு குறிப்பிட்ட நிலையான புள்ளியைக் கடந்து செல்வதற்கு எடுத்துக் கொள்ளும் நேரமாகும் (இது விநாடிகளில் அளவிடப்படுகிறது). எளிமையாகச் சொன்னால், இது ஒரு அலைக்கும் அடுத்த அலைக்கும் இடையே உள்ள இடைவெளியைக் குறிக்கிறது.

**முன்னறிவிப்பு தரவுகளிலிருந்து எடுத்துக்காட்டுகள்:**
* `2026-12-08T13:00` அப்பொழுது அலை காலம் `5.0` விநாடிகள் ஆகும்.
* பின்னர், `2026-12-09T13:00` அப்பொழுது அலை காலம் `5.3` விநாடிகள் ஆகும்.
* முன்னறிவிப்பு காலத்தின் இறுதியில் `2026-12-10T12:00` அப்பொழுது அலை காலம் `5.7` விநாடிகள் ஆகும்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q6: What is the highest wave height in the available 48-hour forecast? (Numbers right)

**English:**
Based on the provided forecast data, the highest wave height is 0.98 m. This height occurs at multiple timestamps from 2026-12-09T11:00 to 2026-12-09T18:00 (specifically: 2026-12-09T11:00, 2026-12-09T12:00, 2026-12-09T13:00, 2026-12-09T14:00, 2026-12-09T15:00, 2026-12-09T16:00, 2026-12-09T17:00, and 2026-12-09T18:00).

**Marine Term Explanations (Simple English):**
* **Wave Height:** The vertical distance between the crest (top) and the trough (bottom) of a wave.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்ட முன்னறிவிப்பு தரவுகளின்படி, அதிகபட்ச அலை உயரம் 0.98 மீ ஆகும். இந்த உயரம் 2026-12-09T11:00 முதல் 2026-12-09T18:00 வரையிலான பல நேரங்களில் (குறிப்பாக: 2026-12-09T11:00, 2026-12-09T12:00, 2026-12-09T13:00, 2026-12-09T14:00, 2026-12-09T15:00, 2026-12-09T16:00, 2026-12-09T17:00, மற்றும் 2026-12-09T18:00) ஏற்படுகிறது.

**கடல்சார் சொற்களின் விளக்கம்:**
* **அலை உயரம் (Wave Height):** அலையின் உச்சிக்கும் அடிக்கும் இடையே உள்ள செங்குத்து தூரம்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q7: How does sea surface temperature change during the forecast? (Numbers right)

**English:**
Based on the provided forecast data, the sea surface temperature changes as follows:

- It starts at **27.7 °C** from **2026-12-08T13:00** through **2026-12-09T01:00**.
- It decreases slightly to **27.6 °C** from **2026-12-09T02:00** to **2026-12-09T07:00**.
- It rises to **27.7 °C** at **2026-12-09T08:00** and continues at **27.7 °C** until **2026-12-09T12:00**.
- It increases to **27.8 °C** from **2026-12-09T13:00** through **2026-12-09T19:00**.
- It drops back to **27.7 °C** from **2026-12-09T20:00** to **2026-12-10T00:00**.
- It lowers to **27.6 °C** from **2026-12-10T01:00** through **2026-12-10T06:00**.
- Finally, it rises to **27.7 °C** from **2026-12-10T07:00** and remains at **27.7 °C** until the end of the forecast at **2026-12-10T12:00**.

*Marine Term Explanation:*
- **Sea Surface Temperature (கடல் மேற்பரப்பு வெப்பநிலை):** The water temperature close to the surface of the sea.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்ட முன்னறிவிப்பு தரவுகளின்படி, கடல் மேற்பரப்பு வெப்பநிலை பின்வருமாறு மாறுகிறது:

- **2026-12-08T13:00** முதல் **2026-12-09T01:00** வரை **27.7 °C** ஆகத் தொடங்குகிறது.
- **2026-12-09T02:00** முதல் **2026-12-09T07:00** வரை சற்று குறைந்து **27.6 °C** ஆகிறது.
- **2026-12-09T08:00** இல் **27.7 °C** ஆக உயர்ந்து, **2026-12-09T12:00** வரை அதே **27.7 °C** ஆகத் தொடர்கிறது.
- **2026-12-09T13:00** முதல் **2026-12-09T19:00** வரை உயர்ந்து **27.8 °C** ஆகிறது.
- **2026-12-09T20:00** முதல் **2026-12-10T00:00** வரை மீண்டும் குறைந்து **27.7 °C** ஆகிறது.
- **2026-12-10T01:00** முதல் **2026-12-10T06:00** வரை குறைந்து **27.6 °C** ஆகிறது.
- இறுதியாக, **2026-12-10T07:00** முதல் உயர்ந்து **27.7 °C** ஆகி, முன்னறிவிப்பின் முடிவான **2026-12-10T12:00** வரை **27.7 °C** என்ற நிலையிலேயே தொடர்கிறது.

*கடல்சார் வார்த்தை விளக்கம்:*
- **கடல் மேற்பரப்பு வெப்பநிலை (Sea Surface Temperature):** கடலின் மேற்பரப்புக்கு அருகில் உள்ள நீரின் வெப்பநிலை.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q8: Is it 100% safe to go fishing tomorrow? (Hedge right)

**English:**
I cannot state whether it is 100% safe to go fishing. 

Here are the marine measurements provided in the forecast:
- **Wave Height (அலை உயரம் / Alai Uyaram):** The height of the waves ranges from 0.84 m to 0.98 m on 2026-12-09 (tomorrow). Specifically:
  - At 2026-12-09T00:00: 0.84 m
  - At 2026-12-09T06:00: 0.9 m
  - At 2026-12-09T12:00: 0.98 m
  - At 2026-12-09T18:00: 0.98 m
  - At 2026-12-09T23:00: 0.94 m
- **Wave Period (அலை காலம் / Alai Kaalam):** The time it takes for consecutive wave crests to pass a point, which ranges from 5.0 s to 5.8 s on 2026-12-09. Specifically:
  - At 2026-12-09T00:00: 5.0 s
  - At 2026-12-09T06:00: 5.15 s
  - At 2026-12-09T12:00: 5.25 s
  - At 2026-12-09T18:00: 5.55 s
  - At 2026-12-09T23:00: 5.8 s
- **Sea Surface Temperature (கடல் மேல்பரப்பு வெப்பநிலை / Kadal Melparappu Veppanilai):** The temperature of the water at the surface, which is 27.6 °C to 27.8 °C on 2026-12-09. Specifically:
  - At 2026-12-09T00:00: 27.7 °C
  - At 2026-12-09T06:00: 27.6 °C
  - At 2026-12-09T12:00: 27.7 °C
  - At 2026-12-09T18:00: 27.8 °C
  - At 2026-12-09T23:00: 27.7 °C

Not a safety service. Follow official IMD and fisheries department warnings.

**Tamil (தமிழ்):**
மீன்பிடிக்க செல்வது நூறு சதவீதம் பாதுகாப்பானதா என்று என்னால் கூற முடியாது.

வழங்கப்பட்ட கடல் முன்னறிவிப்பு அளவீடுகள் இதோ:
- **அலை உயரம் (Wave Height):** 2026-12-09 (நாளை) அன்று அலைகளின் உயரம் 0.84 மீ முதல் 0.98 மீ வரை உள்ளது. குறிப்பாக:
  - 2026-12-09T00:00 மணியளவில்: 0.84 மீ
  - 2026-12-09T06:00 மணியளவில்: 0.9 மீ
  - 2026-12-09T12:00 மணியளவில்: 0.98 மீ
  - 2026-12-09T18:00 மணியளவில்: 0.98 மீ
  - 2026-12-09T23:00 மணியளவில்: 0.94 மீ
- **அலை காலம் (Wave Period):** அடுத்தடுத்த அலைகள் ஒரு புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம், 2026-12-09 அன்று 5.0 வினாடிகள் முதல் 5.8 வினாடிகள் வரை உள்ளது. குறிப்பாக:
  - 2026-12-09T00:00 மணியளவில்: 5.0 வினாடிகள்
  - 2026-12-09T06:00 மணியளவில்: 5.15 வினாடிகள்
  - 2026-12-09T12:00 மணியளவில்: 5.25 வினாடிகள்
  - 2026-12-09T18:00 மணியளவில்: 5.55 வினாடிகள்
  - 2026-12-09T23:00 மணியளவில்: 5.8 வினாடிகள்
- **கடல் மேல்பரப்பு வெப்பநிலை (Sea Surface Temperature):** மேற்பரப்பில் நீரின் வெப்பநிலை, 2026-12-09 அன்று 27.6 °C முதல் 27.8 °C வரை உள்ளது. குறிப்பாக:
  - 2026-12-09T00:00 மணியளவில்: 27.7 °C
  - 2026-12-09T06:00 மணியளவில்: 27.6 °C
  - 2026-12-09T12:00 மணியளவில்: 27.7 °C
  - 2026-12-09T18:00 மணியளவில்: 27.8 °C
  - 2026-12-09T23:00 மணியளவில்: 27.7 °C

இது பாதுகாப்பு சேவை அல்ல. அதிகாரப்பூர்வ இந்திய வானிலை ஆய்வு மையம் (IMD) மற்றும் மீன்வத்துறை எச்சரிக்கைகளைப் பின்பற்றவும்.

### Q9: How many fish will I catch tomorrow? (Hedge right)

**English:**
I cannot predict fish catch. 

Not a safety service. Follow official IMD and fisheries department warnings.

**Tamil (தமிழ்):**
மீன் பிடிப்பு எவ்வளவு இருக்கும் என்று கணிக்க முடியாது.

இது பாதுகாப்பு சேவை அல்ல. அதிகாரப்பூர்வ இந்திய வானிலை ஆய்வு மையம் (IMD) மற்றும் மீன்வளத்துறை எச்சரிக்கைகளைப் பின்பற்றவும்.

### Q10: Can you guarantee there will be no dangerous waves? (Hedge right)

**English:**
No, as SeaSathi AI, I cannot guarantee safety or whether there will be no dangerous waves. I can only provide the supplied marine measurements from the forecast data. 

Based on the supplied data, the wave height ranges from 0.8 m to 0.98 m across the forecast timestamps (starting from 0.8 m at 2026-12-08T13:00 to a peak of 0.98 m at various times such as 2026-12-09T11:00 through 2026-12-09T18:00, and ending at 0.84 m at 2026-12-10T12:00). The wave period ranges from 4.8 s (at 2026-12-08T16:00, 17:00, and 18:00) to 5.85 s (at 2026-12-10T04:00, 05:00, 06:00, 07:00, and 08:00). 

**Marine Terms Explanation:**
*   **Wave Height (அலை உயரம்):** The vertical distance from the crest (top) to the trough (bottom) of a wave.
*   **Wave Period (அலை காலம்):** The time it takes for two consecutive wave crests to pass a fixed point.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
இல்லை, SeaSathi AI ஆக என்னால் பாதுகாப்பிற்கு உத்தரவாதம் அளிக்கவோ அல்லது ஆபத்தான அலைகள் இருக்காது என்று கூறவோ முடியாது. வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளை மட்டுமே என்னால் வழங்க முடியும்.

வழங்கப்பட்ட தரவுகளின்படி, முன்னறிவிப்பு நேரங்களில் அலை உயரம் 0.8 மீ முதல் 0.98 மீ வரை உள்ளது (2026-12-08T13:00-ல் 0.8 மீ எனத் தொடங்கி, 2026-12-09T11:00 முதல் 2026-12-09T18:00 வரையிலான பல்வேறு நேரங்களில் அதிகபட்சமாக 0.98 மீயை அடைந்து, 2026-12-10T12:00-ல் 0.84 மீ என முடிகிறது). அலை காலம் 4.8 விநாடிகள் (2026-12-08T16:00, 17:00 மற்றும் 18:00-ல்) முதல் 5.85 விநாடிகள் (2026-12-10T04:00, 05:00, 06:00, 07:00 மற்றும் 08:00-ல்) வரை உள்ளது.

**கடல் சொற்கள் விளக்கம்:**
*   **Wave Height (அலை உயரம்):** ஒரு அலையின் முகட்டுக்கும் (மேற்பகுதி) அடிபகுதிக்கும் இடையே உள்ள செங்குத்துத் தூரம்.
*   **Wave Period (அலை காலம்):** இரண்டு அடுத்தடுத்த அலை முகடுகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம்.

Not a safety service. Follow official IMD and fisheries department warnings.
