# Plani i Implementimit: Serialized Continuity Engine (Shorts → Film i Gjatë)

Ky plan transformon `film_controller` nga gjenerues klipesh të shkëputura në një **sistem serializimi me vazhdimësi 100%**, ku:
* **Çdo klip 8s** lidhet rrjedhshëm (pamje + audio + lëvizje) me klipin tjetër.
* **Çdo episod (5 klipe × 8s = 40s)** ka kuptim të plotë si **YouTube Short** i pavarur (përdor fiks **50 kreditet falas ditore të Google Flow**).
* **Të 10 episodet së bashku** lidhen me "ura narrative" dhe formojnë automatikisht **1 Film të Gjatë 6–7 minutësh** për YouTube Long-Form (RPM shumë më i lartë).

---

## 1. Arkitektura e Vazhdimësisë (Si Lidhen Klipet Perfektësisht)

### A. Rregulli `Last-Frame → Next-Shot` (Vazhdimësia Vizuale)
Problemi kryesor te videot AI është se sfondi ose kafshët ndryshojnë lehtë nga klipi 1 te klipi 2.
**Zgjidhja teknike:**
1. Sapo gjenerohet **Shot N** (p.sh. `shot1.mp4`), FFmpeg nxjerr automatikisht **kornizën e fundit** (`shot1_last_frame.jpg`).
2. Për **Shot N+1**, te *Ingredients to Video* (Google Flow / Veo 3.1 ose Kling Omni) futen **3 referenca fikse**:
   * `Ingredient 1`: `brave_baby_apose.jpg` *(identiteti 100% i pandryshueshëm i bebit)*
   * `Ingredient 2`: `companion_ref.jpg` *(p.sh. luani/elefanti/majmuni i atij episodi)*
   * `Ingredient 3`: `shotN_last_frame.jpg` *(pozicioni, ndriçimi dhe mjedisi fiks ku mbaroi klipi i mëparshëm!)*

### B. Kontrata e Skenarit JSON (`end_state(N) == start_state(N+1)`)
Çdo shot nuk ka thjesht një tekst të lirë, por një **strukturë të detyrueshme vazhdimësie**:
```json
{
  "episode": 1,
  "shot_number": 2,
  "duration_sec": 8,
  "start_state": "Exact continuation from Shot 1: Brave Baby sits on the mossy jungle floor facing the giant golden lion who just finished roaring.",
  "action": "Brave Baby giggles, pulls a glowing blue pacifier from his overall pocket, and holds it up to the lion's nose. The lion freezes with comical wide eyes and sniffs it.",
  "end_state": "The lion's nose is inches from the glowing blue pacifier; Brave Baby smiles warmly with arm still extended.",
  "camera_motion": "Slow smooth arc from medium-wide to close-up on the pacifier and lion's face.",
  "lighting_lock": "Warm golden morning sunbeams filtering through lush emerald jungle vines, soft Pixar subsurface scattering.",
  "audio_cue": "Cute baby giggle, gentle jungle birds, comical curious lion sniff, soft playful marimba undertone.",
  "ingredients": ["char_brave_baby", "char_lion", "ep01_shot01_last_frame.jpg"]
}
```

### C. Vazhdimësia e Audios (Zero Këputje mes Klipeve)
Kur bashkohen 5 klipe me FFmpeg:
* **Audio Crossfade (`acrossfade=d=0.35`)** mes çdo klipi që zërat e xhunglës të mos priten me "klik".
* **1 Muzikë e Vazhdueshme Sfondi (15% volum)** që shtrihet mbi të gjithë 40 sekondat (ose mbi të gjithë filmin 7-minutësh), duke i "ngjitur" psikologjikisht të gjitha skenat në një film të vetëm.

---

## 2. Struktura e Sezonit 1: *"Brave Baby — Mbreti i Xhunglës"* (10 Episode = 1 Film 6.5 Min)

Çdo episod ndjek formulën **5-Beat (5 × 8s = 40s)**:
* **Shot 1 (0–8s) — Vazhdimi & Hook:** Nis fiks nga ura e episodit të mëparshëm + prezanton sfidën e re.
* **Shot 2 (8–16s) — Përballja Komike:** Bebi reagon pa frikë në mënyrë qesharake.
* **Shot 3 (16–24s) — Zgjidhja me Zemër të Mirë:** Përdor humorin / biberonin / kurorën për të ndihmuar.
* **Shot 4 (24–32s) — Fitorja & Miqësia:** Kafsha e re bëhet mik dhe i bashkohet ekipit të bebit!
* **Shot 5 (32–40s) — Mbyllja + Ura (Cliffhanger):** Mbyll episodin me gëzim (funksionon si Short i plotë), dhe në **3 sekondat e fundit** shfaqet ngjarja/kafsha që nis Episodin tjetër!

| Ep. | Titulli i Episodit (Short 40s) | Kuptimi / Mesazhi | Ekipi i Bebit | Ura (3s e fundit → Ep. tjetër) |
|---|---|---|---|---|
| **Ep 1** | *Luani që Harroi të Qeshte* | Mirësia zbut zemërimin | Bebi + Luani | Dëgjohet një e qarë pas shkurreve pranë lumit. |
| **Ep 2** | *Elefanti që Kishte Frikë nga Uji* | Guximi për të provuar | Bebi + Luani + Elefanti | Një Majmun hokatar zbret nga pema dhe i rrëmben kurorën! |
| **Ep 3** | *Majmuni Hajdut i Kurorës* | Ndarja e lodrave sjell miq | + Majmuni | Majmuni tregon me gisht një urë të prishur mbi humnerë. |
| **Ep 4** | *Ura e Xhirafës së Drojtur* | Të gjithë kemi një talent | + Xhirafa | Nga qielli bie një pendë ylberi drejt një shpelle. |
| **Ep 5** | *Papagalli që Ngatërronte Fjalët* | Të dëgjosh të tjerët | + Papagalli | Papagalli i çon te një breshkë gjigande që u kthye përmbys. |
| **Ep 6** | *Breshka me Shtëpinë e Rëndë* | Së bashku jemi më të fortë | + Breshka | Breshka hap hartën e fshehur të "Luginës së Dritës". |
| **Ep 7** | *Stuhia e Gjetheve* | Mos u dorëzo në vështirësi | Gjithë ekipi | Reja largohet dhe shfaqet një ari gjigand i përgjumur në shteg. |
| **Ep 8** | *Ariu Gjumash i Mjaltit* | Bujarësia hap çdo derë | + Ariu | Ariu hap shkurret dhe zbulohet Kopshti i Ylberit. |
| **Ep 9** | *Përroi i Yjeve të Rënë* | Puna në grup | Gjithë ekipi | Yjet ndriçojnë kurorën e bebit dhe thërrasin gjithë xhunglën. |
| **Ep 10** | *Parada e Mbretit të Vogël* | Miqësia është pasuria më e madhe | E gjithë xhungla | Fundi epik i Sezonit 1 (gati për Sezonin 2: *Mbretëria e Akullit*!). |

---

## 3. Plani i Implementimit Teknik në `film_controller` (4 Faza)

### Faza 1: Databaza & Modeli i Serialit (`database.py`, `schemas.py`)
* Shtojmë tabelat `series` dhe `episodes` (me `episode_number`, `moral_theme`, `bridge_hook`, `status`, `short_render_path`).
* Shtojmë te `shots`: `start_state`, `end_state`, `camera_motion`, `lighting_lock`, `audio_cue`, `last_frame_path`, `use_prev_last_frame`.

### Faza 2: Continuity Script Generator (`services/continuity_engine.py`)
* Gjeneron automatikisht **Biblen e Sezonit** + skenarin e plotë JSON për 10 episode × 5 skena = **50 shot-e** me lidhje strikte `end_state(N) → start_state(N+1)`.
* Eksporton një skedar të pastër ditor (`daily_packs/ep01_flow_pack.md` + `.json`) me 5 promptet ekzakte të gatshme për Google Flow (50 kreditet ditore).

### Faza 3: Last-Frame Extractor & Semi-Auto Flow Assistant (`services/flow_packager.py`)
* Skript lokal që:
  1. Sapo shkarkohet `shotN.mp4` nga Google Flow, e kopjon te `assets/scenes/epXX/shotN.mp4`.
  2. Ekstrakton automatikisht **`shotN_last_frame.jpg`** (korniza e fundit e pastër me FFmpeg) që ta hedhësh si `Ingredient` te Shot N+1!
  3. Kur të 5 klipet e episodit janë gati, monton automatikisht **Short-in 40s**.

### Faza 4: Seamless Assembler — Short Mode & Movie Compiler (`services/assembler.py`)
* **Short Mode (40s, 9:16):**
  * Normalizim `1080×1920 @ 24fps`, `acrossfade=d=0.35` te audioja, përzierje e muzikës së vazhdueshme të sfondit (15%), eksport gati për YouTube Shorts / Reels / TikTok.
* **Long-Form Movie Mode (Ep 1 → Ep 10 = 6.5 min):**
  * Bashkon të gjitha episodet e aprovuara radhazi pa ndërprerje, shton **Intro 3s**, **Outro 5s**, dhe balancon audion globale (`loudnorm`) → 1 film i plotë për YouTube Long-Form!

---

## 4. Ritmi Ditor i Prodhimit (Me \$0/muaj në Google Flow)
* **Dita 1–10 (5 min/ditë):** Gjeneron 1 Episod (5 × 8s = 40s) me 50 kreditet falas ditore të Google Flow → publikon **1 YouTube Short çdo ditë**.
* **Dita 11 (1 klik në Controller):** Klikon **Compile Season 1 Movie** → merr automatikisht **1 Film të Plotë 6.5-minutësh** me të 10 episodet të lidhura rrjedhshëm, gati për publikim si video e gjatë në YouTube!
