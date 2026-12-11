"""
Management command to seed medication database with common Ethiopian medications.
"""
from django.core.management.base import BaseCommand
from apps.prescriptions.models import Medication, Pharmacy
from apps.organizations.models import Facility


class Command(BaseCommand):
    help = 'Seed medication database with common medications'
    
    def handle(self, *args, **options):
        self.stdout.write('Seeding medication database...')
        
        medications_data = [
            # Antibiotics
            {
                'name': 'Amoxicillin',
                'generic_name': 'Amoxicillin',
                'drug_class': 'Penicillin Antibiotic',
                'category': 'antibiotic',
                'dosage_forms': ['capsule', 'tablet', 'oral suspension'],
                'strengths': ['250mg', '500mg', '125mg/5mL'],
                'routes': ['oral'],
                'is_controlled': False,
                'indications': 'Treatment of bacterial infections',
                'side_effects': 'Diarrhea, nausea, rash',
                'warnings': 'May cause allergic reactions in penicillin-sensitive patients'
            },
            {
                'name': 'Ciprofloxacin',
                'generic_name': 'Ciprofloxacin',
                'drug_class': 'Fluoroquinolone Antibiotic',
                'category': 'antibiotic',
                'dosage_forms': ['tablet'],
                'strengths': ['250mg', '500mg', '750mg'],
                'routes': ['oral', 'IV'],
                'is_controlled': False,
                'indications': 'Treatment of bacterial infections',
                'side_effects': 'Nausea, diarrhea, dizziness',
                'warnings': 'May cause tendon rupture, avoid in children'
            },
            {
                'name': 'Metronidazole',
                'generic_name': 'Metronidazole',
                'drug_class': 'Nitroimidazole Antibiotic',
                'category': 'antibiotic',
                'dosage_forms': ['tablet', 'IV solution'],
                'strengths': ['250mg', '500mg'],
                'routes': ['oral', 'IV'],
                'is_controlled': False,
                'indications': 'Treatment of anaerobic bacterial and protozoal infections',
                'side_effects': 'Metallic taste, nausea',
                'warnings': 'Avoid alcohol during and 48h after treatment'
            },
            
            # Analgesics
            {
                'name': 'Paracetamol',
                'generic_name': 'Acetaminophen',
                'brand_names': ['Tylenol', 'Panadol'],
                'drug_class': 'Analgesic/Antipyretic',
                'category': 'analgesic',
                'dosage_forms': ['tablet', 'capsule', 'oral suspension', 'suppository'],
                'strengths': ['500mg', '1000mg', '120mg/5mL'],
                'routes': ['oral', 'rectal'],
                'is_controlled': False,
                'is_otc': True,
                'indications': 'Pain relief, fever reduction',
                'side_effects': 'Rare at therapeutic doses',
                'warnings': 'Liver toxicity at high doses (>4g/day)'
            },
            {
                'name': 'Ibuprofen',
                'generic_name': 'Ibuprofen',
                'brand_names': ['Advil', 'Motrin'],
                'drug_class': 'NSAID',
                'category': 'analgesic',
                'dosage_forms': ['tablet', 'capsule', 'oral suspension'],
                'strengths': ['200mg', '400mg', '600mg', '100mg/5mL'],
                'routes': ['oral'],
                'is_controlled': False,
                'is_otc': True,
                'indications': 'Pain relief, inflammation, fever',
                'side_effects': 'GI upset, ulcers',
                'warnings': 'Use with caution in kidney disease, bleeding disorders'
            },
            {
                'name': 'Tramadol',
                'generic_name': 'Tramadol',
                'drug_class': 'Opioid Analgesic',
                'category': 'analgesic',
                'dosage_forms': ['tablet', 'capsule'],
                'strengths': ['50mg', '100mg'],
                'routes': ['oral'],
                'is_controlled': True,
                'schedule': 'IV',
                'is_high_risk': True,
                'indications': 'Moderate to moderately severe pain',
                'side_effects': 'Dizziness, nausea, constipation',
                'warnings': 'Risk of addiction, seizures, respiratory depression'
            },
            
            # Antihypertensives
            {
                'name': 'Amlodipine',
                'generic_name': 'Amlodipine',
                'drug_class': 'Calcium Channel Blocker',
                'category': 'antihypertensive',
                'dosage_forms': ['tablet'],
                'strengths': ['5mg', '10mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'indications': 'Hypertension, angina',
                'side_effects': 'Peripheral edema, headache, flushing',
                'warnings': 'Monitor blood pressure regularly'
            },
            {
                'name': 'Enalapril',
                'generic_name': 'Enalapril',
                'drug_class': 'ACE Inhibitor',
                'category': 'antihypertensive',
                'dosage_forms': ['tablet'],
                'strengths': ['2.5mg', '5mg', '10mg', '20mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'indications': 'Hypertension, heart failure',
                'side_effects': 'Dry cough, dizziness, hyperkalemia',
                'warnings': 'Contraindicated in pregnancy'
            },
            {
                'name': 'Hydrochlorothiazide',
                'generic_name': 'Hydrochlorothiazide',
                'drug_class': 'Thiazide Diuretic',
                'category': 'antihypertensive',
                'dosage_forms': ['tablet'],
                'strengths': ['12.5mg', '25mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'indications': 'Hypertension, edema',
                'side_effects': 'Hypokalemia, dizziness, increased urination',
                'warnings': 'Monitor electrolytes'
            },
            
            # Antidiabetics
            {
                'name': 'Metformin',
                'generic_name': 'Metformin',
                'drug_class': 'Biguanide',
                'category': 'antidiabetic',
                'dosage_forms': ['tablet', 'extended-release tablet'],
                'strengths': ['500mg', '850mg', '1000mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'indications': 'Type 2 diabetes mellitus',
                'side_effects': 'GI upset, diarrhea, lactic acidosis (rare)',
                'warnings': 'Contraindicated in renal impairment'
            },
            {
                'name': 'Glibenclamide',
                'generic_name': 'Glibenclamide',
                'brand_names': ['Glyburide'],
                'drug_class': 'Sulfonylurea',
                'category': 'antidiabetic',
                'dosage_forms': ['tablet'],
                'strengths': ['2.5mg', '5mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'is_high_risk': True,
                'indications': 'Type 2 diabetes mellitus',
                'side_effects': 'Hypoglycemia, weight gain',
                'warnings': 'Risk of severe hypoglycemia, monitor blood glucose'
            },
            
            # Cardiovascular
            {
                'name': 'Atorvastatin',
                'generic_name': 'Atorvastatin',
                'brand_names': ['Lipitor'],
                'drug_class': 'Statin',
                'category': 'cardiovascular',
                'dosage_forms': ['tablet'],
                'strengths': ['10mg', '20mg', '40mg', '80mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'requires_monitoring': True,
                'indications': 'High cholesterol, cardiovascular disease prevention',
                'side_effects': 'Muscle pain, elevated liver enzymes',
                'warnings': 'Monitor liver function, risk of rhabdomyolysis'
            },
            {
                'name': 'Aspirin',
                'generic_name': 'Acetylsalicylic Acid',
                'drug_class': 'Antiplatelet',
                'category': 'cardiovascular',
                'dosage_forms': ['tablet'],
                'strengths': ['75mg', '100mg', '325mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'is_otc': True,
                'indications': 'Cardiovascular disease prevention, pain relief',
                'side_effects': 'GI bleeding, bruising',
                'warnings': 'Avoid in active bleeding, children with viral infections'
            },
            
            # Respiratory
            {
                'name': 'Salbutamol',
                'generic_name': 'Salbutamol',
                'brand_names': ['Albuterol', 'Ventolin'],
                'drug_class': 'Beta-2 Agonist',
                'category': 'respiratory',
                'dosage_forms': ['inhaler', 'nebulizer solution', 'tablet'],
                'strengths': ['100mcg/dose', '2mg', '4mg'],
                'routes': ['inhalation', 'oral'],
                'is_controlled': False,
                'indications': 'Asthma, COPD, bronchospasm',
                'side_effects': 'Tremor, tachycardia, nervousness',
                'warnings': 'Overuse may indicate poor asthma control'
            },
            
            # GI
            {
                'name': 'Omeprazole',
                'generic_name': 'Omeprazole',
                'drug_class': 'Proton Pump Inhibitor',
                'category': 'gastrointestinal',
                'dosage_forms': ['capsule', 'tablet'],
                'strengths': ['20mg', '40mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'indications': 'GERD, peptic ulcer, Zollinger-Ellison syndrome',
                'side_effects': 'Headache, abdominal pain, diarrhea',
                'warnings': 'Long-term use may increase fracture risk'
            },
            
            # Anti-inflammatory
            {
                'name': 'Prednisone',
                'generic_name': 'Prednisone',
                'drug_class': 'Corticosteroid',
                'category': 'antiinflammatory',
                'dosage_forms': ['tablet'],
                'strengths': ['5mg', '10mg', '20mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'is_high_risk': True,
                'indications': 'Inflammation, autoimmune conditions, allergies',
                'side_effects': 'Weight gain, mood changes, immunosuppression',
                'warnings': 'Do not stop suddenly, taper dose'
            },
            
            # Vitamins
            {
                'name': 'Folic Acid',
                'generic_name': 'Folic Acid',
                'drug_class': 'Vitamin',
                'category': 'vitamin',
                'dosage_forms': ['tablet'],
                'strengths': ['1mg', '5mg'],
                'routes': ['oral'],
                'is_controlled': False,
                'is_otc': True,
                'indications': 'Folate deficiency, pregnancy supplementation',
                'side_effects': 'Rare',
                'warnings': 'May mask vitamin B12 deficiency'
            },
            {
                'name': 'Vitamin B Complex',
                'generic_name': 'B-Complex Vitamins',
                'drug_class': 'Vitamin',
                'category': 'vitamin',
                'dosage_forms': ['tablet', 'capsule'],
                'strengths': ['Various combinations'],
                'routes': ['oral'],
                'is_controlled': False,
                'is_otc': True,
                'indications': 'Vitamin B deficiency, nutritional support',
                'side_effects': 'Rare, yellow urine',
                'warnings': 'None significant'
            },
        ]
        
        # Create medications
        created_count = 0
        for med_data in medications_data:
            medication, created = Medication.objects.get_or_create(
                name=med_data['name'],
                generic_name=med_data['generic_name'],
                defaults=med_data
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created: {medication.name}'))
            else:
                self.stdout.write(f'  - Exists: {medication.name}')
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Medication seeding complete! Created {created_count} new medications.'))
        self.stdout.write(f'Total medications in database: {Medication.objects.count()}')
        
        # Create sample pharmacies
        self.stdout.write('\nSeeding pharmacies...')
        facility = Facility.objects.first()
        
        if not facility:
            self.stdout.write(self.style.WARNING('  ⚠ No facility found. Skipping pharmacy creation.'))
            return
        
        pharmacies_data = [
            {
                'name': 'Main Hospital Pharmacy',
                'license_number': 'PH-2024-001',
                'address_line1': 'Main Campus Building A',
                'city': 'Addis Ababa',
                'state': 'Addis Ababa',
                'postal_code': '1000',
                'phone': '+251 11 123 4567',
                'is_24_hour': True,
                'accepts_e_prescriptions': True,
                'offers_delivery': False,
                'is_preferred': True,
                'network_type': 'hospital',
            },
            {
                'name': 'Bole Pharmacy',
                'license_number': 'PH-2024-002',
                'address_line1': 'Bole Road, Next to Edna Mall',
                'city': 'Addis Ababa',
                'state': 'Addis Ababa',
                'postal_code': '1000',
                'phone': '+251 11 234 5678',
                'is_24_hour': False,
                'accepts_e_prescriptions': True,
                'offers_delivery': True,
                'is_preferred': True,
                'network_type': 'chain',
            },
            {
                'name': 'Merkato Community Pharmacy',
                'license_number': 'PH-2024-003',
                'address_line1': 'Merkato, Near Atikilt Tera',
                'city': 'Addis Ababa',
                'state': 'Addis Ababa',
                'postal_code': '1000',
                'phone': '+251 11 345 6789',
                'is_24_hour': False,
                'accepts_e_prescriptions': True,
                'offers_delivery': False,
                'is_preferred': False,
                'network_type': 'independent',
            },
        ]
        
        pharmacy_created_count = 0
        for pharm_data in pharmacies_data:
            pharmacy, created = Pharmacy.objects.get_or_create(
                license_number=pharm_data['license_number'],
                defaults={**pharm_data, 'facility': facility}
            )
            if created:
                pharmacy_created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created: {pharmacy.name}'))
            else:
                self.stdout.write(f'  - Exists: {pharmacy.name}')
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Pharmacy seeding complete! Created {pharmacy_created_count} new pharmacies.'))
        self.stdout.write(f'Total pharmacies in database: {Pharmacy.objects.count()}')
