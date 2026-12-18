#!/usr/bin/env python3
"""RQ2 final automated check (19 Dec 2026): apply the hand-verified fixes to nlp_project_rq2_items_v2.csv.
Checker: gpt-6.2-sol (raw/nlp_project_rq2_finalcheck_raw.jsonl, results nlp_project_rq2_finalcheck_results.csv).
Every fix below was checked by hand against the original, the edited draft and the English reference. Only clear errors were fixed:
agreement / case errors caused by a replacement, duplicated words, broken phrases, options changed by mistake, and replacements with a wrong
medical meaning (restored to the original English term, or replaced by a correct Urdu term). Suggestions that only rewrote inherited wording or
were style preferences were not applied.
Writes nlp_project_rq2_items_final.csv and nlp_project_rq2_finalcheck_changelog.csv (new files; v2 is not modified).
"""
import csv, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = f'{HERE}/nlp_project_rq2_items_v2.csv'
OUT = f'{HERE}/nlp_project_rq2_items_final.csv'
LOG = f'{HERE}/nlp_project_rq2_finalcheck_changelog.csv'

G, M, D, O, S = 'grammar/agreement', 'medical term', 'duplicated words', 'option changed by mistake', 'spelling'
# (item_id, script, [(old, new), ...], category, note)
FIXES = [
 # --- grammar / agreement / broken phrases caused by a replacement
 ('bioasq-5c57216e07647bbc4b000018', 'UR', [('طبی آزمائش میں', 'طبی آزمائشوں میں')], G, 'plural "clinical trials" became singular'),
 ('bioasq-5e3c6e15b5b409ea53000023', 'UR', [('دو لڑیوں والا ڈی این اے میں', 'دو لڑیوں والے ڈی این اے میں')], G, 'oblique والے needed before میں'),
 ('bioasq-6228b3553a8413c65300008b', 'UR', [('آنکھ کی بیماری میں', 'آنکھوں کی بیماریوں میں')], G, 'plural "diseases of the eye" became singular'),
 ('bioasq-627a6ef856bf9aee6f000020', 'RU', [('barhti hui khopri', 'barhe hue khopri')], G, 'dabao is masculine'),
 ('bioasq-627a6ef856bf9aee6f000020', 'UR', [('بڑھتی ہوئی کھوپڑی', 'بڑھے ہوئے کھوپڑی')], G, 'دباؤ is masculine'),
 ('medmcqa-03072fac-4647-4c94-816b-41a3e44a72a1', 'RU', [('jadon ki calcium ka jamna kab mukammal hoti', 'jadon mein calcium ka jamna kab mukammal hota')], G, 'jamna is masculine; calcification of roots'),
 ('medmcqa-03072fac-4647-4c94-816b-41a3e44a72a1', 'UR', [('جڑوں کی کیلشیم کا جمنا کب مکمل ہوتی', 'جڑوں میں کیلشیم کا جمنا کب مکمل ہوتا')], G, 'جمنا is masculine'),
 ('medmcqa-b4bc58aa-2cda-4903-9111-bb1517f8513b', 'RU', [('Falx cerebri ki calcium ka jamna dekhi jati', 'Falx cerebri mein calcium ka jamna dekha jata')], G, 'jamna is masculine'),
 ('medmcqa-b4bc58aa-2cda-4903-9111-bb1517f8513b', 'UR', [('فالکس سیریبری کی کیلشیم کا جمنا دیکھی جاتی', 'فالکس سیریبری میں کیلشیم کا جمنا دیکھا جاتا')], G, 'جمنا is masculine'),
 ('medmcqa-10b14133-7f8a-43dd-ab66-b0cfd0c784c2', 'RU', [('koi sojan nahi hota', 'koi sojan nahi hoti')], G, 'sojan is feminine'),
 ('medmcqa-10b14133-7f8a-43dd-ab66-b0cfd0c784c2', 'UR', [('کوئی سوجن نہیں ہوتا', 'کوئی سوجن نہیں ہوتی')], G, 'سوجن is feminine'),
 ('medmcqa-292be6a1-f5da-4d67-8ae1-ae4d05a5f4a4', 'RU', [('Kaun si asab mutasir hui thi', 'Kaun sa asab mutasir hua tha')], G, 'asab is masculine'),
 ('medmcqa-292be6a1-f5da-4d67-8ae1-ae4d05a5f4a4', 'UR', [('کون سی عصب متاثر ہوئی تھی', 'کون سا عصب متاثر ہوا تھا')], G, 'عصب is masculine'),
 ('medmcqa-20f29076-98f9-479b-a77b-96fae28d5689', 'RU', [('daura, baar baar khoon aana peshab mein aur', 'daure, baar baar khoon aane peshab mein aur')], G, 'oblique forms before ke saath'),
 ('medmcqa-3f5b3234-71dc-4d1e-a1fe-265407c17c5a', 'RU', [('pidaishi bimari ke', 'pidaishi bimariyon ke')], G, 'plural "congenital diseases" became singular'),
 ('medmcqa-3f5b3234-71dc-4d1e-a1fe-265407c17c5a', 'UR', [('پیدائشی بیماری کے', 'پیدائشی بیماریوں کے')], G, 'plural became singular'),
 ('medmcqa-514ac65d-87cb-47b7-b8b0-ffc36253753f', 'RU', [('kaunsi tariqa-e-kaar', 'kaunsa tariqa-e-kaar'), ('deewar deewar', 'deewar'), ('istemal ki jati hai', 'istemal kiya jata hai')], G, 'tariqa-e-kaar is masculine; deewar duplicated by the replacement'),
 ('medmcqa-639123bc-8fe4-40b6-966d-a564fb9c9dd7', 'RU', [('kis maddah ke jama', 'kis madde ke jama')], G, 'oblique madde before ke'),
 ('medmcqa-639123bc-8fe4-40b6-966d-a564fb9c9dd7', 'UR', [('سیسے کا زہر میں', 'سیسے کے زہر میں'), ('کس مادہ کے جمع', 'کس مادے کے جمع')], G, 'oblique کے / مادے before postpositions'),
 ('medmcqa-3b566437-e44a-4c6a-a0e1-973042e5819c', 'RU', [('Resha jo seedha Purkinje cell of chotay dimagh tak pohanchti hain, woh in mein se kis se nikalti hain', 'Reshay jo seedha chotay dimagh ke Purkinje cell tak pohanchte hain, woh in mein se kis se nikalte hain')], G, 'plural fibres; English "of" left between the words'),
 ('medmcqa-3b566437-e44a-4c6a-a0e1-973042e5819c', 'UR', [('پرکنجے سیل آف چھوٹے دماغ', 'چھوٹے دماغ کے پرکنجے سیل')], G, 'English "آف" left between the words'),
 ('medmcqa-6eb7d429-53f8-4d51-b861-81ab063b0973', 'RU', [('Raal daant', 'Raal ke daant')], G, 'resin teeth = Raal ke daant'),
 ('medmcqa-d061fd99-52bd-470b-a2c6-09b66b66cc8b', 'RU', [('ki haddi kho jati hain', 'ki haddi kho jati hai')], G, 'singular haddi'),
 ('medmcqa-d061fd99-52bd-470b-a2c6-09b66b66cc8b', 'UR', [('کی ہڈی ختم ہو جاتی ہیں', 'کی ہڈی ختم ہو جاتی ہے')], G, 'singular ہڈی'),
 ('medmcqa-e0ea5246-43ba-48c4-a316-7e93709f39ae', 'RU', [('poore chehre ka trauma lagi ho', 'poore chehre ka trauma laga ho')], G, 'trauma is masculine'),
 ('medmcqa-e0ea5246-43ba-48c4-a316-7e93709f39ae', 'UR', [('پورے چہرے کا ٹروما لگی ہو', 'پورے چہرے کا ٹروما لگا ہو')], G, 'ٹروما is masculine'),
 ('medmcqa-ec80b06d-855f-41f7-82cf-8aa8d8ec9571', 'RU', [('hissi reshey juri hoti hain', 'hissi reshey juray hotay hain')], G, 'masculine plural reshey'),
 ('medmcqa-ec80b06d-855f-41f7-82cf-8aa8d8ec9571', 'UR', [('حسی ریشے جڑی ہوتی ہیں', 'حسی ریشے جڑے ہوتے ہیں')], G, 'masculine plural ریشے'),
 ('medmcqa-f6bb3faa-6ccb-4838-a2d9-1ae2f2d63e7d', 'RU', [('qisam ki muh ka candidiasis', 'qisam ki munh ki candidiasis')], G, 'ka/ki agreement'),
 ('medmcqa-f6bb3faa-6ccb-4838-a2d9-1ae2f2d63e7d', 'UR', [('قسم کی منہ کا کینڈیڈیاسس', 'قسم کی منہ کی کینڈیڈیاسس')], G, 'کا/کی agreement'),
 ('medmcqa-fab914c7-2813-4300-bddb-e6815e4e6597', 'RU', [('reed ki haddi ka bohat zyada naso wala rasoli', 'reed ki haddi ki bohat zyada naso wali rasoli')], G, 'rasoli is feminine'),
 ('medmcqa-fab914c7-2813-4300-bddb-e6815e4e6597', 'UR', [('ریڑھ کی ہڈی کا بہت زیادہ نسی والا رسولی', 'ریڑھ کی ہڈی کی بہت زیادہ نسی والی رسولی')], G, 'رسولی is feminine'),
 ('medmcqa-376472be-1031-446f-abbd-f35a14669d7f', 'UR', [('ہڈی کا ٹوٹنا کر چکا ہے', 'توڑ چکا ہے')], G, 'noun phrase ہڈی کا ٹوٹنا used as a verb'),
 ('medmcqa-44bb378d-cada-475a-88a0-1383d314bae0', 'RU', [('gehri daant ka sarna hai', 'gehri sarhan hai')], G, 'broken phrase from caries -> daant ka sarna'),
 ('medmcqa-44bb378d-cada-475a-88a0-1383d314bae0', 'UR', [('گہری دانت کا سڑنا ہے', 'گہری سڑن ہے')], G, 'broken phrase'),
 ('medmcqa-5bfd1b1b-9631-4170-b708-e0504da5086e', 'RU', [('shadid dard-e-pet ka oopri hissa aur', 'pait ke oopri hisse mein shadid dard aur'), ('upper pet ka oopri hissa mein', 'upper pet ke oopri hisse mein')], G, 'epigastrium phrase did not fit the slot'),
 ('medmcqa-5bfd1b1b-9631-4170-b708-e0504da5086e', 'UR', [('شدید دردِ پیٹ کا اوپری حصہ اور', 'پیٹ کے اوپری حصے میں شدید درد اور'), ('اپر پیٹ کا اوپری حصہ میں', 'اپر پیٹ کے اوپری حصے میں')], G, 'epigastrium phrase did not fit the slot'),
 ('medmcqa-9f529003-8d44-442b-8dfc-f839e7f96a72', 'RU', [('hangami shoba mein aaya', 'hangami shobay mein aaya'), ('massive khansi mein khoon aane ki tareekh', 'khansi mein massive khoon aane ki tareekh')], G, 'oblique shobay; "massive" describes the bleeding, not the cough'),
 ('medmcqa-9f529003-8d44-442b-8dfc-f839e7f96a72', 'UR', [('ہنگامی شعبہ میں آیا', 'ہنگامی شعبے میں آیا'), ('massive کھانسی میں خون آنے کی تاریخ', 'کھانسی میں massive خون آنے کی تاریخ')], G, 'oblique شعبے; massive describes the bleeding'),
 ('medqa-0834', 'RU', [('massive jigar ke khaliyon ka mar jana ki wajah se', 'jigar ke khaliyon ke massive mar jane ki wajah se'), ('kaun sa mukammal behosh karne wali dawa', 'kaun si mukammal behosh karne wali dawa')], G, 'broken phrase; dawa is feminine'),
 ('mmlu-clinical_knowledge-094', 'RU', [('mareez jild ka neela parna hai', 'mareez ki jild neeli par gayi ho')], G, 'cyanosed phrase not grammatical in the slot'),
 ('mmlu-clinical_knowledge-094', 'UR', [('مریض نیلا پڑنا ہے', 'مریض کی جلد نیلی پڑ گئی ہو')], G, 'cyanosed phrase not grammatical in the slot'),
 ('mmlu-college_biology-088', 'RU', [('kaun sa baaft', 'kaun si baaft'), ('paida karega?', 'paida karegi?')], G, 'baaft is feminine'),
 ('mmlu-college_biology-088', 'UR', [('کون سا بافت', 'کون سی بافت'), ('پیدا کرے گا؟', 'پیدا کرے گی؟')], G, 'بافت is feminine'),
 ('mmlu-college_medicine-005', 'RU', [('Charbeela tezaab mitochondria', 'Charbelay tezaab mitochondria')], G, 'plural fatty acids'),
 ('mmlu-college_medicine-005', 'UR', [('چربیلا تیزاب مائٹوکنڈریا', 'چربیلے تیزاب مائٹوکنڈریا')], G, 'plural fatty acids'),
 ('mmlu-college_medicine-059', 'UR', [('صلاحیت بڑھاتا ہے', 'صلاحیت بڑھاتی ہے')], G, 'تربیت is feminine'),
 ('pubmedqa-23992109', 'UR', [('بایومیarkers کی معائنہ', 'بایومارکرز کا معائنہ')], G, 'معائنہ is masculine'),
 ('pubmedqa-11833948', 'RU', [('oopari hisse ke haddi ke tootne', 'oopari hisse ke tootne')], D, 'extra haddi ke from fracture -> haddi ke tootne'),
 ('pubmedqa-11833948', 'UR', [('اوپری حصے کے ہڈی کے ٹوٹنے', 'اوپری حصے کے ٹوٹنے')], D, 'extra ہڈی کے'),
 # --- duplicated words / phrases
 ('medmcqa-6ec2995f-3b3d-495c-8768-98368ad2b08d', 'RU', [('zaati hifazati samaan (zaati hifazati samaan)', 'zaati hifazati samaan')], D, 'abbreviation and expansion both replaced'),
 ('medmcqa-6ec2995f-3b3d-495c-8768-98368ad2b08d', 'UR', [('ذاتی حفاظتی سامان (ذاتی حفاظتی سامان)', 'ذاتی حفاظتی سامان')], D, 'abbreviation and expansion both replaced'),
 ('medmcqa-96b90e71-5964-4438-8852-9bf9af38ad44', 'RU', [('donon taraf ka kata hua hont aur taloo (donon taraf ka kata hua hont aur taloo)', 'donon taraf ka kata hua hont aur taloo')], D, 'BCLP and its expansion both replaced'),
 ('medmcqa-6e531ec3-8023-4ebd-b746-d9f8c48af9cd', 'UR', [('غیر ایکسرے کا طریقہ طریقہ برائے', 'غیر ایکسرے کا طریقہ برائے')], D, 'طریقہ duplicated'),
 ('medmcqa-bba8abed-d437-429f-bb4d-fd224fc9ead8', 'RU', [('door wali deewar deewar', 'door wali deewar')], D, 'deewar duplicated'),
 ('medqa-0900', 'RU', [('(khoon ke surkh khaliyon ka ausat hajm)', '(MCV)'), ('(iron ko jorne ki kul salahiyat)', '(TIBC)')], D, 'abbreviations MCV and TIBC replaced by the same expansion'),
 ('medqa-1032', 'RU', [('dil ki sharyan dil ka daura', 'dil ki sharyan ka daura'), ('bypass (bypass)', 'bypass (CABG)')], D, 'dil duplicated; CABG replaced by bypass inside (bypass)'),
 ('medqa-1051', 'RU', [('gehri gahri ragon', 'gehri ragon')], D, 'gehri duplicated'),
 # --- option text changed although only the stem should be edited
 ('medmcqa-018e350b-8675-4b2d-99a2-eba98fe07f31', 'RU', [('d) Depressed bachay ke sar ka narm hissa', 'd) Depressed fontanelle')], O, 'option d restored to the original'),
 ('medmcqa-018e350b-8675-4b2d-99a2-eba98fe07f31', 'UR', [('d) سر کا دھنسا ہوا نرم حصہ', 'd) ڈیپریسڈ فانٹانیل')], O, 'option d restored to the original'),
 # --- spelling of a replaced word
 ('medmcqa-c196913e-1147-43ad-a9f5-69199b85b03e', 'RU', [('Uprit jabray', 'Oopri jabray')], S, 'Uprit misspelt'),
 ('medmcqa-78cde0de-1205-4bcb-a646-992a909fd268', 'RU', [('nawazaida bachon', 'nauzaida bachon')], S, 'nawazaida misspelt'),
 ('medmcqa-10050537-157e-47df-8995-ca68cd67467e', 'UR', [('أنول', 'آنول')], S, 'أنول misspelt'),
 # --- wrong medical meaning: restore the original English term (it is a code-mixed word again, logged)
 ('bioasq-603291f21cb411341a000146', 'RU', [('moawin dawa ke tor', 'adjuvant ke tor')], M, 'moawin dawa = adjunct drug, not adjuvant; restored adjuvant'),
 ('bioasq-603291f21cb411341a000146', 'UR', [('معاون دوا کے طور', 'ایڈجوانٹ کے طور')], M, 'restored ایڈجوانٹ'),
 ('bioasq-643c396457b1c7a31500002d', 'RU', [('corona virus ke sampark', 'COVID-19 ke sampark')], M, 'COVID-19 replaced by the broader corona virus; restored'),
 ('bioasq-643c396457b1c7a31500002d', 'UR', [('کورونا وائرس کے سمپرک', 'COVID-19 کے سمپرک'), ('کوئی دوا دستیاب ہے؟', 'کوئی دوائیں دستیاب ہیں؟')], M, 'restored COVID-19 and the plural'),
 ('medmcqa-149f4170-803d-4034-acb3-776c0abd48b5', 'RU', [('Sahara yahan', 'Anchorage yahan')], M, 'Sahara = general support, not orthodontic anchorage; restored'),
 ('medmcqa-149f4170-803d-4034-acb3-776c0abd48b5', 'UR', [('سہارا یہاں', 'انکریج یہاں')], M, 'restored انکریج'),
 ('medmcqa-1a217f0a-2e93-40b4-b07c-79904e521375', 'RU', [('jo chambal ko', 'jo herpes zoster ko')], M, 'chambal is not herpes zoster; restored'),
 ('medmcqa-1a217f0a-2e93-40b4-b07c-79904e521375', 'UR', [('جو چبل کو', 'جو ہرپیس زوسٹر کو')], M, 'restored ہرپیس زوسٹر'),
 ('medmcqa-363aca43-6b66-4640-9cfe-93057f5c50f1', 'RU', [('attack of dard-e-dil mein', 'attack of angina mein')], M, 'dard-e-dil is any heart pain; restored angina'),
 ('medmcqa-d1bdce43-2f6d-47ee-9957-2bff4b27d2ce', 'RU', [('Mani', 'Sperm')], M, 'Mani = semen, not sperm; restored'),
 ('medmcqa-d1bdce43-2f6d-47ee-9957-2bff4b27d2ce', 'UR', [('منی', 'اسپرم')], M, 'restored اسپرم'),
 ('medmcqa-d3298813-ec9f-4fb0-8f6d-be5d39543480', 'RU', [('daarh par khala tayar', 'daarh par cavity tayar')], M, 'khala = generic void, not a dental cavity; restored'),
 ('medmcqa-d3298813-ec9f-4fb0-8f6d-be5d39543480', 'UR', [('داڑھ پر خلا تیار', 'داڑھ پر کیویٹی تیار')], M, 'restored کیویٹی'),
 ('medmcqa-f6cf71c5-7ca4-43a2-893a-f459548c5132', 'RU', [('odontoblasts khala tayar', 'odontoblasts cavity tayar')], M, 'restored cavity'),
 ('medmcqa-f6cf71c5-7ca4-43a2-893a-f459548c5132', 'UR', [('اوڈونٹوبلاستز خلا تیار', 'اوڈونٹوبلاستز کیویٹی تیار')], M, 'restored کیویٹی'),
 ('medmcqa-b6833505-da89-49aa-91a8-5fd27d7333fe', 'RU', [('Garre ki haddi ke infection ke', "Garre ki osteomyelitis ke")], M, 'bone infection is broader than osteomyelitis and breaks the name; restored'),
 ('medmcqa-b6833505-da89-49aa-91a8-5fd27d7333fe', 'UR', [('گرے کی ہڈی کے انفیکشن کے', 'گرے کی اوسٹیومیلیٹس کے')], M, 'restored'),
 ('medmcqa-756277e4-4420-466e-adee-3aee112a7b69', 'RU', [('kaunsa moaayna karna', 'kaunsa test karna')], M, 'test -> moaayna confuses test with examination; restored'),
 ('medmcqa-756277e4-4420-466e-adee-3aee112a7b69', 'UR', [('کون سا معائنہ کرنا', 'کون سا ٹیسٹ کرنا')], M, 'restored ٹیسٹ'),
 ('medmcqa-042b726b-d9b3-45ed-99c6-840e0c215a76', 'RU', [('Endocarditis ke zakhm ki jagah', 'Endocarditis ke lesion ki jagah')], M, 'zakhm = wound; restored lesion'),
 ('medmcqa-042b726b-d9b3-45ed-99c6-840e0c215a76', 'UR', [('Endocarditis کے زخم کی جگہ', 'Endocarditis کے lesion کی جگہ')], M, 'restored lesion'),
 ('medmcqa-6345cacc-9150-4410-8add-3153eaed701c', 'RU', [('kisi zakhm ki wajah', 'kisi lesion ki wajah')], M, 'restored lesion'),
 ('medmcqa-6345cacc-9150-4410-8add-3153eaed701c', 'UR', [('کسی زخم کی وجہ', 'کسی لیشن کی وجہ')], M, 'restored لیشن'),
 ('medmcqa-376472be-1031-446f-abbd-f35a14669d7f', 'RU', [('periapical zakham', 'periapical lesion')], M, 'restored lesion'),
 ('medmcqa-376472be-1031-446f-abbd-f35a14669d7f', 'UR', [('پیری ایپیکل زخم', 'پیری ایپیکل لیژن')], M, 'restored لیژن'),
 ('medmcqa-65819e7c-73c5-4f7e-bed7-9a8d74c207ac', 'RU', [('jarrah ne house surgeon se kaha', 'jarrah ne intern se kaha')], M, 'intern became house surgeon; restored intern'),
 ('medmcqa-65819e7c-73c5-4f7e-bed7-9a8d74c207ac', 'UR', [('جراح نے ہاؤس سرجن سے کہا', 'جراح نے انٹرن سے کہا')], M, 'restored انٹرن'),
 ('medmcqa-ac920278-1568-4a55-a4f2-114832edb868', 'RU', [('jo local anesthesia se sun karna', 'jo infiltration se sun karna')], M, 'infiltration became the broader local anesthesia; restored'),
 ('medmcqa-26124571-60c3-4509-9c33-981bc3b40054', 'RU', [('Surkh dane kahan', 'Maculopapular rash kahan')], M, 'Surkh dane does not mean maculopapular rash; restored'),
 ('medmcqa-26124571-60c3-4509-9c33-981bc3b40054', 'UR', [('سرخ دانے کہاں', 'میکلوپیپولر ریش کہاں')], M, 'restored'),
 ('medqa-0630', 'RU', [('uski oxygen ki miqdar 78%', 'uski oxygen saturation 78%')], M, 'oxygen amount is not oxygen saturation; restored'),
 ('medqa-1032', 'RU', [('oxygen ki miqdar room air par', 'oxygen saturation room air par')], M, 'restored oxygen saturation'),
 ('mmlu-professional_medicine-018', 'RU', [('pulse oximetry oxygen ki miqdar 89%', 'pulse oximetry oxygen saturation 89%')], M, 'restored oxygen saturation'),
 ('mmlu-clinical_knowledge-094', 'RU', [('oxygen ki miqdar ka level', 'oxygen saturation level')], M, 'restored oxygen saturation'),
 ('mmlu-clinical_knowledge-094', 'UR', [('آکسیجن کی مقدار کا لیول', 'آکسیجن سیچوریشن لیول')], M, 'restored آکسیجن سیچوریشن لیول'),
 # --- wrong medical meaning: correct Urdu term
 ('bioasq-601d72e61cb411341a000039', 'RU', [('qabl az waqt barhapa aik', 'qabl az waqt barhape ki bimari aik')], M, 'progeria is a disease; also fixes feminine hoti agreement'),
 ('bioasq-601d72e61cb411341a000039', 'UR', [('قبل از وقت بڑھاپا ایک', 'قبل از وقت بڑھاپے کی بیماری ایک')], M, 'progeria is a disease'),
 ('medmcqa-ee615bdf-30fc-4478-9571-f6694c0a5e21', 'RU', [('Barhay huay gudood', 'Barhay huay lozay')], M, 'gudood = glands, not tonsils'),
 ('medmcqa-a02c8fe4-9c6b-4d40-8e5d-9870b83a73cb', 'RU', [('halq ke jakrao ke ilaaj', 'hanjare ke tashannuj ke ilaaj')], M, 'laryngospasm = spasm of the larynx (hanjara), not throat tightness'),
 ('medmcqa-a02c8fe4-9c6b-4d40-8e5d-9870b83a73cb', 'UR', [('حلق کے جکڑاؤ کے علاج', 'حنجرے کے تشنج کے علاج')], M, 'larynx = حنجرہ'),
 ('mmlu-anatomy-031', 'RU', [('dauran halaq mein dakhil', 'dauran hanjaray mein dakhil')], M, 'larynx = حنجرہ (halaq = throat/pharynx)'),
 ('mmlu-anatomy-031', 'UR', [('دوران حلق میں داخل', 'دوران حنجرے میں داخل')], M, 'larynx = حنجرہ'),
 ('medmcqa-b3554a03-5d0e-42ef-8033-6b3062193ae1', 'RU', [('usay halaq ke kai juvenile', 'usay hanjaray ke kai juvenile')], M, 'larynx = حنجرہ'),
 ('medmcqa-b3554a03-5d0e-42ef-8033-6b3062193ae1', 'UR', [('اسے حلق کے کئی', 'اسے حنجرے کے کئی')], M, 'larynx = حنجرہ'),
 ('mmlu-anatomy-131', 'RU', [('nizam e ghudad naqla ka master gland', 'nizam e ghudad-e-samma ka master gland')], M, 'endocrine glands = ghudad-e-samma'),
 ('mmlu-anatomy-131', 'UR', [('نظام غدد ناقلہ کا ماسٹر', 'نظامِ غددِ صمّاء کا ماسٹر')], M, 'endocrine glands = غددِ صمّاء'),
 ('medmcqa-72d687b1-942c-421b-9ba3-e6bc9312161e', 'RU', [('Kate hue hont non-union', 'Hont ka shigaf non-union')], M, 'Kate hue hont = cut lips; cleft lip = hont ka shigaf; also fixes plural agreement'),
 ('medmcqa-72d687b1-942c-421b-9ba3-e6bc9312161e', 'UR', [('کٹے ہوئے ہونٹ نان یونین', 'ہونٹ کا شگاف نان یونین')], M, 'cleft lip = ہونٹ کا شگاف'),
 ('medmcqa-48428d91-80f8-46e2-8068-09ec761d5638', 'RU', [('Gardan ki wareed ke dabao', 'Wadaji wareed ke dabao')], M, 'JVP is the jugular (wadaji) vein pressure'),
 ('medmcqa-48428d91-80f8-46e2-8068-09ec761d5638', 'UR', [('گردن کی ورید کے دباؤ', 'وداجی ورید کے دباؤ')], M, 'JVP = وداجی ورید'),
 ('medmcqa-36b43626-f928-486f-b724-abecea127f62', 'RU', [('cecum ke cancer ke mareez', 'cecum ke carcinoma ke mareez'), ('darmiyani cheere approach ke zariye', 'darmiyani cheere ke zariye')], M, 'carcinoma -> cancer is broader; leftover approach duplicated the phrase'),
 ('medmcqa-36b43626-f928-486f-b724-abecea127f62', 'UR', [('سیکم کے کینسر کے مریض', 'سیکم کے کارسینوما کے مریض'), ('درمیانی چیرے اپروچ کے ذریعے', 'درمیانی چیرے کے ذریعے')], M, 'same'),
 ('mmlu-anatomy-022', 'RU', [('lymphatic nizam ka bahao hai', 'lymphatic nikalnay ka rasta hai')], M, 'drainage path became "flow of the lymphatic system"; restored drainage wording'),
 ('mmlu-anatomy-022', 'UR', [('لمفی نظام کا بہاؤ ہے۔', 'لمفیٹک نکلنے کا راستہ ہے۔')], M, 'restored drainage wording'),
]
VITAL = [('medqa-0864', 'RU'), ('medqa-0900', 'RU'), ('medqa-1213', 'RU'), ('mmlu-professional_medicine-018', 'RU'), ('mmlu-professional_medicine-034', 'RU'), ('mmlu-professional_medicine-270', 'RU')]
for k in VITAL:
    FIXES.append((k[0], k[1], [('buniadi alamat', 'hayati alamat')], M, 'vital signs -> buniadi alamat means basic symptoms (same issue as in the v2 slim review); hayati alamat = vital signs'))
FIXES.append(('medmcqa-ff070552-6e90-4e3b-ad82-918bed4d632c', 'UR', [('بنیادی علامات', 'حیاتی علامات')], M, 'vital signs -> بنیادی علامات means basic symptoms'))


def main():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    cols = list(rows[0].keys())
    idx = {(r['item_id'], r['script']): r for r in rows}
    before = {k: r['edited_draft'] for k, r in idx.items()}
    log = []
    for iid, sc, reps, cat, note in FIXES:
        r = idx[(iid, sc)]
        assert r['changed'] == 'yes', (iid, sc)
        start = r['edited_draft']
        for old, new in reps:
            n = r['edited_draft'].count(old)
            assert n >= 1, (iid, sc, old)
            r['edited_draft'] = r['edited_draft'].replace(old, new)
        log.append(dict(item_id=iid, script=sc, category=cat, replacements=' ;; '.join(f'{a} -> {b}' for a, b in reps), note=note,
                        edited_before=start, edited_after=r['edited_draft']))
    for r in rows:
        k = (r['item_id'], r['script'])
        r['edited_v2'] = before[k]
        r['finalcheck_fix_applied'] = 'yes' if r['edited_draft'] != before[k] else 'no'
        r['changed'] = 'yes' if r['edited_draft'].strip() != r['original'].strip() else 'no'
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols + ['edited_v2', 'finalcheck_fix_applied']); w.writeheader(); w.writerows(rows)
    with open(LOG, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(log[0].keys())); w.writeheader(); w.writerows(log)
    import collections
    ch = [r for r in rows if r['changed'] == 'yes']
    print('fix entries', len(log), 'rows fixed', sum(r['finalcheck_fix_applied'] == 'yes' for r in rows))
    print('changed rows final', len(ch), collections.Counter(r['script'] for r in ch))
    print(collections.Counter(l['category'] for l in log))
    keys = collections.Counter((l['item_id'], l['script']) for l in log)
    print('rows touched', len(keys), [k for k, v in keys.items() if v > 1])

if __name__ == '__main__':
    main()
