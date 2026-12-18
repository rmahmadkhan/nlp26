# terms sheet of the slim review: unresolved disagreements, chosen by impact (frequency) and substance.
REVIEW = ['fracture','vital signs','vitals','larynx','cavity','x-ray','chest x-ray','capillary','epigastrium','lesion','nerve','tissue',
 'diabetic','fluid resuscitation','guarding','mass','oxygen saturation','oxygen saturation level','appendix','herpes zoster','sperm','histology',
 'cardiovascular disease','cardiopulmonary resuscitation','coronary artery bypass graft','covid-19','emergency room','immunization','intravenous',
 'endotracheal tube','lipid profile','manic episode','stridor','type 2 diabetes mellitus','midline diastema','lateral incisor']
# non-obvious auto-fixes the reviewer should confirm (already applied in v2)
CONFIRM = ['caries','hypertension','breast cancer','local anesthesia','stain','inguinal','typhoid fever','mutation','casualty department','malignancy','diabetic_x']
CONFIRM = [t for t in CONFIRM if t != 'diabetic_x']
