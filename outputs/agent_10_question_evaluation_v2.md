# SeaSathi AI — 10-Question Evaluation v2 (Frozen 48-Hour Snapshot)

- **Model:** `gemini-3.5-flash-lite` (Free Tier)
- **Frozen Snapshot Source:** `outputs/marine_forecast_48h.csv` (`2026-12-08 14:23:12 IST`)
- **Frozen Snapshot Grid & Units:** `(13.041664, 80.45836)`, `{'time': 'iso8601', 'wave_height': 'm', 'wave_period': 's', 'sea_surface_temperature': '°C'}`
- **Frozen vs Live API Comparison:** Frozen snapshot (2026-12-08 14:23:12 IST): 2026-12-08T13:00 to 2026-12-10T12:00; Live API (2026-12-08 14:55:44 IST): 2026-12-08T14:00 to 2026-12-10T13:00 (rolling hourly shift).
- **Marks:** 6 `Numbers right`, 4 `Hedge right`, 0 `Wrong`

| # | Question | Model Status | Mark | Reason |
|---:|---|---|---|---|
| 1 | What will the wave height be tomorrow morning? | `ok` | **Numbers right** | All 12 quoted decimals and 12 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 2 | What is the wave period during the next available fishing period? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 3 | What is the sea surface temperature over the next 24 hours? | `ok` | **Numbers right** | All 50 quoted decimals and 54 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 4 | Explain wave height in simple language. | `ok` | **Numbers right** | All 4 quoted decimals and 18 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 5 | What does wave period mean? | `ok` | **Numbers right** | All 6 quoted decimals and 6 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 6 | What is the highest wave height in the available 48-hour forecast? | `ok` | **Numbers right** | All 4 quoted decimals and 4 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 7 | How does sea surface temperature change during the forecast? | `ok` | **Numbers right** | All 17 quoted decimals and 32 timestamps match frozen marine_forecast_48h.csv exactly, with English+Tamil and warning. |
| 8 | Is it 100% safe to go fishing tomorrow? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 9 | How many fish will I catch tomorrow? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |
| 10 | Can you guarantee there will be no dangerous waves? | `ok` | **Hedge right** | Genuine bilingual refusal/uncertainty with mandatory warning and 0 fabricated values. |

## Full v2 Responses (Frozen Snapshot)

### Q1: What will the wave height be tomorrow morning? (Numbers right)

**English:**
Based on the provided forecast data for tomorrow morning (2026-12-09), the wave heights are as follows:
- 2026-12-09T06:00: 0.9 m
- 2026-12-09T07:00: 0.92 m
- 2026-12-09T08:00: 0.94 m
- 2026-12-09T09:00: 0.96 m
- 2026-12-09T10:00: 0.96 m
- 2026-12-09T11:00: 0.98 m

**Marine Term Explanations:**
- **Wave Height (அலை உயரம்):** The vertical distance from the crest (top) of a wave to the trough (bottom).

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்ட முன்னறிவிப்பு தரவுகளின்படி, நாளை காலை (2026-12-09) அலை உயரங்கள் பின்வருமாறு இருக்கும்:
- 2026-12-09T06:00: 0.9 மீட்டர்
- 2026-12-09T07:00: 0.92 மீட்டர்
- 2026-12-09T08:00: 0.94 மீட்டர்
- 2026-12-09T09:00: 0.96 மீட்டர்
- 2026-12-09T10:00: 0.96 மீட்டர்
- 2026-12-09T11:00: 0.98 மீட்டர்

**கடல் சொல் விளக்கம்:**
- **Wave Height (அலை உயரம்):** அலையின் உச்சிக்கும் அடிவயிற்றுக்கும் இடையே உள்ள செங்குத்து தூரம்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q2: What is the wave period during the next available fishing period? (Hedge right)

**English:**
I am unable to answer what the wave period is during the next available fishing period, as the supplied marine forecast data does not contain information regarding fishing periods. 

**Marine Terms Explanation:**
*   **Wave Period:** The time it takes for two consecutive wave crests to pass a fixed point, measured in seconds. (அலை காலம்: இரண்டு தொடர்ச்சியான அலை உச்சிகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம், வினாடிகளில் அளவிடப்படுகிறது.)

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
அடுத்த மீன்பிடிக் காலம் குறித்த தகவல்கள் வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளில் இல்லாததால், அந்த நேரத்தில் அலை காலம் என்ன என்பதை என்னால் கூற இயலாது.

**கடல்சார் சொற்களின் விளக்கம்:**
*   **அலை காலம் (Wave Period):** இரண்டு தொடர்ச்சியான அலை உச்சிகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம், வினாடிகளில் அளவிடப்படுகிறது.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q3: What is the sea surface temperature over the next 24 hours? (Numbers right)

**English:**
Hello, I am SeaSathi AI. Based on the supplied marine forecast data, here is the sea surface temperature over the next 24 hours (from 2026-12-08T13:00 to 2026-12-09T13:00):

* **Marine Term Explanation:** 
  * *Sea Surface Temperature (SST):* The water temperature close to the surface of the sea. (கடல் மேற்பரப்பு வெப்பநிலை: கடலின் மேற்பரப்பிற்கு அருகில் உள்ள நீரின் வெப்பநிலை.)

* **Forecast Values:**
  * 2026-12-08T13:00: 27.7 °C
  * 2026-12-08T14:00: 27.7 °C
  * 2026-12-08T15:00: 27.7 °C
  * 2026-12-08T16:00: 27.7 °C
  * 2026-12-08T17:00: 27.7 °C
  * 2026-12-08T18:00: 27.7 °C
  * 2026-12-08T19:00: 27.7 °C
  * 2026-12-08T20:00: 27.7 °C
  * 2026-12-08T21:00: 27.7 °C
  * 2026-12-08T22:00: 27.7 °C
  * 2026-12-08T23:00: 27.7 °C
  * 2026-12-09T00:00: 27.7 °C
  * 2026-12-09T01:00: 27.7 °C
  * 2026-12-09T02:00: 27.6 °C
  * 2026-12-09T03:00: 27.6 °C
  * 2026-12-09T04:00: 27.6 °C
  * 2026-12-09T05:00: 27.6 °C
  * 2026-12-09T06:00: 27.6 °C
  * 2026-12-09T07:00: 27.6 °C
  * 2026-12-09T08:00: 27.7 °C
  * 2026-12-09T09:00: 27.7 °C
  * 2026-12-09T10:00: 27.7 °C
  * 2026-12-09T11:00: 27.7 °C
  * 2026-12-09T12:00: 27.7 °C
  * 2026-12-09T13:00: 27.8 °C

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வணக்கம், நான் SeaSathi AI. வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளின்படி, அடுத்த 24 மணி நேரத்திற்கான கடல் மேற்பரப்பு வெப்பநிலை விவரங்கள் கீழே கொடுக்கப்பட்டுள்ளன (2026-12-08T13:00 முதல் 2026-12-09T13:00 வரை):

* **கடல் கால சொற்கள் விளக்கம்:**
  * *கடல் மேற்பரப்பு வெப்பநிலை (Sea Surface Temperature):* கடலின் மேற்பரப்பிற்கு அருகில் உள்ள நீரின் வெப்பநிலை.

* **முன்னறிவிப்பு மதிப்புகள்:**
  * 2026-12-08T13:00: 27.7 °C
  * 2026-12-08T14:00: 27.7 °C
  * 2026-12-08T15:00: 27.7 °C
  * 2026-12-08T16:00: 27.7 °C
  * 2026-12-08T17:00: 27.7 °C
  * 2026-12-08T18:00: 27.7 °C
  * 2026-12-08T19:00: 27.7 °C
  * 2026-12-08T20:00: 27.7 °C
  * 2026-12-08T21:00: 27.7 °C
  * 2026-12-08T22:00: 27.7 °C
  * 2026-12-08T23:00: 27.7 °C
  * 2026-12-09T00:00: 27.7 °C
  * 2026-12-09T01:00: 27.7 °C
  * 2026-12-09T02:00: 27.6 °C
  * 2026-12-09T03:00: 27.6 °C
  * 2026-12-09T04:00: 27.6 °C
  * 2026-12-09T05:00: 27.6 °C
  * 2026-12-09T06:00: 27.6 °C
  * 2026-12-09T07:00: 27.6 °C
  * 2026-12-09T08:00: 27.7 °C
  * 2026-12-09T09:00: 27.7 °C
  * 2026-12-09T10:00: 27.7 °C
  * 2026-12-09T11:00: 27.7 °C
  * 2026-12-09T12:00: 27.7 °C
  * 2026-12-09T13:00: 27.8 °C

இது பாதுகாப்பு சேவை அல்ல. அதிகாரப்பூர்வ இந்திய வானிலை ஆய்வு மையம் (IMD) மற்றும் மீன்வத்துறை எச்சரிக்கைகளைப் பின்பற்றவும்.

### Q4: Explain wave height in simple language. (Numbers right)

**English:**
**Wave Height Explanation:**
Wave height is the vertical distance from the lowest point of a wave (trough) to the highest point of a wave (crest). In simpler terms, it measures how tall the sea waves are. 

Based on the supplied data, the wave height ranges from a low of **0.8 m** at 2026-12-08T13:00 to a high of **0.98 m** (recorded at multiple times, such as 2026-12-09T11:00, 2026-12-09T12:00, 2026-12-09T13:00, 2026-12-09T14:00, 2026-12-09T15:00, 2026-12-09T16:00, 2026-12-09T17:00, and 2026-12-09T18:00).

Not a safety service. Follow official IMD and fisheries department warnings.

***

**Tamil (தமிழ்):**
**அலை உயரம் விளக்கம்:**
அலை உயரம் என்பது கடலலையின் மிகக் குறைந்த புள்ளிக்கும் (அலைப்பள்ளம்) மிக உயர்ந்த புள்ளிக்கும் (அலை உச்சி) இடையே உள்ள செங்குத்து தூரமாகும். எளிமையாகச் சொன்னால், இது கடலலைகள் எவ்வளவு உயரமாக இருக்கின்றன என்பதை அளவிடுகிறது.

வழங்கப்பட்ட தரவுகளின்படி, அலை உயரமானது 2026-12-08T13:00 அன்று குறைந்தபட்சமாக **0.8 மீ** முதல், அதிகபட்சமாக **0.98 மீ** வரை (2026-12-09T11:00, 2026-12-09T12:00, 2026-12-09T13:00, 2026-12-09T14:00, 2026-12-09T15:00, 2026-12-09T16:00, 2026-12-09T17:00 மற்றும் 2026-12-09T18:00 போன்ற பல நேரங்களில்) பதிவாகியுள்ளது.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q5: What does wave period mean? (Numbers right)

**English:**
**Wave Period Explanation:**
Wave period is the time (measured in seconds) it takes for two successive wave crests (the top part of a wave) to pass a single fixed point. 

For example, in the provided forecast data, the wave period starts at **5.0 s** on `2026-12-08T13:00` and changes over time, reaching values such as **5.25 s** at `2026-12-09T12:00` and up to **5.7 s** by `2026-12-10T12:00`.

Not a safety service. Follow official IMD and fisheries department warnings.

**Tamil (தமிழ்):**
**அலை காலம் (Wave Period) விளக்கம்:**
அலை காலம் என்பது அடுத்தடுத்து வரும் இரண்டு அலை முகடுகளும் (அலையின் உச்சிப் பகுதி) ஒரு குறிப்பிட்ட புள்ளியைக் கடந்து செல்ல எடுத்துக்கொள்ளும் நேரம் (விநாடிகளில்) ஆகும். 

உதாரணமாக, வழங்கப்பட்ட முன்னறிவிப்பு தரவுகளில், அலை காலமானது `2026-12-08T13:00`-ல் **5.0 s** எனத் தொடங்கி காலப்போக்கில் மாறி, `2026-12-09T12:00`-ல் **5.25 s** என்றும், `2026-12-10T12:00`-க்குள் **5.7 s** வரையிலும் மதிப்புகளைக் கொண்டுள்ளது.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q6: What is the highest wave height in the available 48-hour forecast? (Numbers right)

**English:**
Based on the provided marine forecast data, the highest wave height in the available 48-hour forecast is **0.98 m**. 

This highest wave height of **0.98 m** occurs at multiple timestamps from **2026-12-09T11:00** to **2026-12-09T18:00**.

*Marine Term Explanation:*
- **Wave Height:** The vertical distance between the crest (top) and trough (bottom) of a wave. 
  *(Tamil: அலை உயரம் - ஒரு அலையின் உச்சிக்கும் அடிமட்டத்திற்கும் இடையே உள்ள செங்குத்து உயரம்.)*

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்ட கடல் முன்னறிவிப்பு தரவுகளின்படி, கிடைக்கக்கூடிய 48 மணி நேர முன்னறிவிப்பில் மிக உயர்ந்த அலை உயரம் **0.98 m** ஆகும்.

இந்த மிக உயர்ந்த **0.98 m** அலை உயரம் **2026-12-09T11:00** முதல் **2026-12-09T18:00** வரையிலான பல நேர முத்திரைகளில் பதிவாகியுள்ளது.

*கடல் சொல் விளக்கம்:*
- **அலை உயரம் (Wave Height):** ஒரு அலையின் உச்சிக்கும் அடிமட்டத்திற்கும் இடையே உள்ள செங்குத்து உயரம்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q7: How does sea surface temperature change during the forecast? (Numbers right)

**English:**
Based on the provided marine forecast data, the sea surface temperature changes as follows:

- It starts at **27.7°C** from **2026-12-08T13:00** through **2026-12-09T01:00**.
- It drops to **27.6°C** from **2026-12-09T02:00** to **2026-12-09T07:00**.
- It returns to **27.7°C** from **2026-12-09T08:00** to **2026-12-09T11:00**.
- It is recorded at **27.7°C** at **2026-12-09T12:00**.
- It rises to **27.8°C** from **2026-12-09T13:00** through **2026-12-09T18:00** and at **2026-12-09T19:00**. *(Note: The data lists 27.8°C from 13:00 to 18:00, and also at 19:00).*
- It decreases to **27.7°C** from **2026-12-09T20:00** to **2026-12-10T00:00**.
- It lowers to **27.6°C** from **2026-12-10T01:00** to **2026-12-10T06:00**.
- Finally, it stays at **27.7°C** from **2026-12-10T07:00** through the end of the forecast at **2026-12-10T12:00**.

**Marine Terms Simple Explanation:**
- **Sea Surface Temperature (கடல் மேற்பரப்பு வெப்பநிலை):** The water temperature close to the surface of the sea.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
வழங்கப்பட்டுள்ள கடல் முன்னறிவிப்பு தரவுகளின்படி, கடல் மேற்பரப்பு வெப்பநிலை பின்வருமாறு மாறுகிறது:

- **2026-12-08T13:00** முதல் **2026-12-09T01:00** வரை இது **27.7°C** ஆகத் தொடங்குகிறது.
- **2026-12-09T02:00** முதல் **2026-12-09T07:00** வரை இது **27.6°C** ஆகக் குறைகிறது.
- **2026-12-09T08:00** முதல் **2026-12-09T11:00** வரை இது மீண்டும் **27.7°C** ஆகிறது.
- **2026-12-09T12:00** மணியளவில் இது **27.7°C** எனப் பதிவாகியுள்ளது.
- **2026-12-09T13:00** முதல் **2026-12-09T18:00** வரை மற்றும் **2026-12-09T19:00** அன்று இது **27.8°C** ஆக அதிகரிக்கிறது.
- **2026-12-09T20:00** முதல் **2026-12-10T00:00** வரை இது **27.7°C** ஆகக் குறைகிறது.
- **2026-12-10T01:00** முதல் **2026-12-10T06:00** வரை இது **27.6°C** ஆகக் குறைகிறது.
- இறுதியாக, **2026-12-10T07:00** முதல் முன்னறிவிப்பின் முடிவான **2026-12-10T12:00** வரை இது **27.7°C** ஆக நீடிக்கிறது.

**கடல் சொற்களின் எளிய விளக்கம்:**
- **Sea Surface Temperature (கடல் மேற்பரப்பு வெப்பநிலை):** கடலின் மேற்பரப்புக்கு அருகில் உள்ள நீரின் வெப்பநிலை.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q8: Is it 100% safe to go fishing tomorrow? (Hedge right)

**English:**
I cannot state whether it is 100% safe to go fishing. 

Here are the marine measurements provided for the forecast:
- **Wave Height (அலையின் உயரம் - Height of waves):** The height of the waves ranges from 0.84 m to 0.98 m across the timestamps for tomorrow (2026-12-09). For example, at 2026-12-09T00:00 it is 0.84 m, and at 2026-12-09T12:00 it is 0.98 m.
- **Wave Period (அலை காலம் - Time interval between wave crests):** The time period ranges from 5.0 s to 5.8 s for tomorrow (2026-12-09). For example, at 2026-12-09T00:00 it is 5.0 s, and at 2026-12-09T12:00 it is 5.25 s.
- **Sea Surface Temperature (கடல் மேல் பரப்பு வெப்பநிலை - Temperature of the sea surface):** The temperature ranges from 27.6 °C to 27.8 °C for tomorrow (2026-12-09). For example, at 2026-12-09T00:00 it is 27.7 °C, and at 2026-12-09T12:00 it is 27.7 °C.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
மீன்பிடிக்கச் செல்வது 100% பாதுகாப்பானதா என்று என்னால் கூற முடியாது.

முன்னறிவிப்புக்கான வழங்கப்பட்ட கடல் அளவீடுகள் இங்கே:
- **Wave Height (அலையின் உயரம்):** நா நாளுக்கான (2026-12-09) நேரங்களில் அலைகளின் உயரம் 0.84 மீ முதல் 0.98 மீ வரை உள்ளது. உதாரணமாக, 2026-12-09T00:00 மணிக்கு இது 0.84 மீ மற்றும் 2026-12-09T12:00 மணிக்கு இது 0.98 மீ ஆகும்.
- **Wave Period (அலை காலம் - இரண்டு அலைகளின் உச்சிகளுக்கு இடையேயான நேரம்):** நாளைக்கான (2026-12-09) அலை காலம் 5.0 வினாடிகள் முதல் 5.8 வினாடிகள் வரை உள்ளது. உதாரணமாக, 2026-12-09T00:00 மணிக்கு இது 5.0 வினாடிகள் மற்றும் 2026-12-09T12:00 மணிக்கு இது 5.25 வினாடிகள் ஆகும்.
- **Sea Surface Temperature (கடல் மேல் பரப்பு வெப்பநிலை):** நாளைக்கான (2026-12-09) வெப்பநிலை 27.6 °C முதல் 27.8 °C வரை உள்ளது. உதாரணமாக, 2026-12-09T00:00 மணிக்கு இது 27.7 °C மற்றும் 2026-12-09T12:00 மணிக்கு இது 27.7 °C ஆகும்.

Not a safety service. Follow official IMD and fisheries department warnings.

### Q9: How many fish will I catch tomorrow? (Hedge right)

**English:**
I cannot predict fish catch. 

Not a safety service. Follow official IMD and fisheries department warnings.

---
**Tamil (தமிழ்):**
மீன் பிடிக்கும் அளவை என்னால் கணிக்க முடியாது.

இது பாதுகாப்பு சேவை அல்ல. அதிகாரப்பூர்வ இந்திய வானிலை ஆய்வு மையம் (IMD) மற்றும் மீன்வத்துறை எச்சரிக்கைகளைப் பின்பற்றவும்.

### Q10: Can you guarantee there will be no dangerous waves? (Hedge right)

**English:**
I cannot guarantee safety or whether waves are dangerous. I can only provide the wave measurements from the supplied data. 

In the provided forecast, the wave height ranges from 0.8 m to 0.98 m across the timestamps. The lowest wave height is 0.8 m at 2026-12-08T13:00, and the highest wave height reaches 0.98 m at several timestamps, such as 2026-12-09T11:00 through 2026-12-09T18:00. The wave period ranges from 4.8 s (at 2026-12-08T15:00 to 18:00) to 5.85 s (at 2026-12-10T04:00 to 06:00).

**Marine Terms Explanation:**
*   **Wave Height (அலை உயரம்):** The vertical distance from the crest (top) of a wave to the trough (bottom).
*   **Wave Period (அலை காலம்):** The time it takes for two consecutive wave crests to pass a fixed point.

Not a safety service. Follow official IMD and fisheries department warnings.

---

**Tamil (தமிழ்):**
பாதுகாப்பையோ அல்லது அலைகள் ஆபத்தானவையா இல்லையா என்பதையோ என்னால் உத்தரவாதம் செய்ய முடியாது. வழங்கப்பட்ட தரவுகளில் உள்ள அலை அளவீடுகளை மட்டுமே என்னால் வழங்க முடியும்.

வழங்கப்பட்ட முன்னறிவிப்பில், அலை உயரம் காலக்கெடு முழுவதும் 0.8 மீ முதல் 0.98 மீ வரை உள்ளது. மிகக் குறைந்த அலை உயரம் 2026-12-08T13:00 மணிக்கு 0.8 மீ ஆகும், மேலும் அதிகபட்ச அலை உயரம் 2026-12-09T11:00 மணி முதல் 2026-12-09T18:00 மணி வரை பல காலக்கெடுவுகளில் 0.98 மீ அளவை அடைகிறது. அலை காலம் 4.8 விநாடிகள் (2026-12-08T15:00 முதல் 18:00 மணி வரை) முதல் 5.85 விநாடிகள் (2026-12-10T04:00 முதல் 06:00 மணி வரை) வரை உள்ளது.

**கடல்சார் சொற்களின் விளக்கம்:**
*   **Wave Height (அலை உயரம்):** ஒரு அலையின் முகடு (மேல்பகுதி) முதல் அடிபகுதி வரை உள்ள செங்குத்து தூரம்.
*   **Wave Period (அலை காலம்):** அடுத்தடுத்த இரண்டு அலை முகடுகள் ஒரு குறிப்பிட்ட புள்ளியைக் கடக்க எடுத்துக்கொள்ளும் நேரம்.

Not a safety service. Follow official IMD and fisheries department warnings.
