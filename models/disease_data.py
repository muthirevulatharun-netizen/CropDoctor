"""Comprehensive disease information database for supported crops."""

DISEASE_CLASSES = [
    # Tomato
    'Tomato___Bacterial_spot', 'Tomato___Early_blight', 'Tomato___Late_blight',
    'Tomato___Leaf_Mold', 'Tomato___Septoria_leaf_spot', 'Tomato___Spider_mites',
    'Tomato___Target_Spot', 'Tomato___Yellow_Leaf_Curl_Virus',
    'Tomato___Tomato_mosaic_virus', 'Tomato___healthy',
    # Potato
    'Potato___Early_blight', 'Potato___Late_blight', 'Potato___healthy',
    # Corn
    'Corn___Cercospora_leaf_spot', 'Corn___Common_rust', 'Corn___Northern_Leaf_Blight',
    'Corn___healthy',
    # Pepper
    'Pepper___Bacterial_spot', 'Pepper___healthy',
    # Apple
    'Apple___Apple_scab', 'Apple___Black_rot', 'Apple___Cedar_apple_rust',
    'Apple___healthy',
    # Grape
    'Grape___Black_rot', 'Grape___Esca', 'Grape___Leaf_blight',
    'Grape___healthy',
    # Rice (custom classes)
    'Rice___Bacterial_blight', 'Rice___Brown_spot', 'Rice___Leaf_smut',
    'Rice___healthy',
    # Cotton (custom classes)
    'Cotton___Bacterial_blight', 'Cotton___Fusarium_wilt', 'Cotton___Leaf_curl',
    'Cotton___healthy',
]

CROP_DISEASES = {
    'Tomato': [c for c in DISEASE_CLASSES if c.startswith('Tomato')],
    'Potato': [c for c in DISEASE_CLASSES if c.startswith('Potato')],
    'Corn': [c for c in DISEASE_CLASSES if c.startswith('Corn')],
    'Pepper': [c for c in DISEASE_CLASSES if c.startswith('Pepper')],
    'Apple': [c for c in DISEASE_CLASSES if c.startswith('Apple')],
    'Grape': [c for c in DISEASE_CLASSES if c.startswith('Grape')],
    'Rice': [c for c in DISEASE_CLASSES if c.startswith('Rice')],
    'Cotton': [c for c in DISEASE_CLASSES if c.startswith('Cotton')],
}

DISEASE_INFO = {
    'Tomato___Bacterial_spot': {
        'name': 'Bacterial Spot',
        'crop': 'Tomato',
        'symptoms': 'Small, dark, water-soaked spots on leaves, stems, and fruit. Spots may have yellow halos and can merge causing leaf blight.',
        'causes': 'Caused by Xanthomonas bacteria. Spread through splashing water, contaminated tools, and infected seeds.',
        'prevention': 'Use disease-free seeds, rotate crops, avoid overhead irrigation, sanitize tools, and maintain proper spacing.',
        'organic_treatment': 'Apply copper-based fungicides, neem oil spray, and remove infected plant debris.',
        'chemical_treatment': 'Streptomycin sulfate or copper hydroxide sprays. Apply at first sign of disease.',
        'fertilizer': 'Balanced NPK (10-10-10) with calcium supplement to strengthen cell walls.',
        'severity_map': {'low': 30, 'medium': 60, 'high': 85}
    },
    'Tomato___Early_blight': {
        'name': 'Early Blight',
        'crop': 'Tomato',
        'symptoms': 'Dark brown spots with concentric rings (target-like pattern) on lower leaves. Yellowing and leaf drop.',
        'causes': 'Fungus Alternaria solani. Favored by warm, humid conditions and plant stress.',
        'prevention': 'Crop rotation (3 years), mulch soil, prune lower leaves, ensure good air circulation.',
        'organic_treatment': 'Baking soda spray (1 tbsp per gallon), compost tea, remove affected leaves.',
        'chemical_treatment': 'Chlorothalonil or mancozeb fungicides applied every 7-10 days.',
        'fertilizer': 'Low nitrogen, high potassium fertilizer (5-10-10) to reduce susceptibility.',
        'severity_map': {'low': 35, 'medium': 65, 'high': 88}
    },
    'Tomato___Late_blight': {
        'name': 'Late Blight',
        'crop': 'Tomato',
        'symptoms': 'Large, dark, water-soaked lesions on leaves. White fuzzy growth on undersides in humid conditions. Rapid plant collapse.',
        'causes': 'Phytophthora infestans fungus. Spreads rapidly in cool, wet weather.',
        'prevention': 'Plant resistant varieties, avoid overhead watering, destroy infected plants immediately.',
        'organic_treatment': 'Copper fungicide, remove and destroy all infected tissue.',
        'chemical_treatment': 'Chlorothalonil, mancozeb, or metalaxyl-based fungicides.',
        'fertilizer': 'Avoid excess nitrogen. Use phosphorus-rich fertilizer for root health.',
        'severity_map': {'low': 40, 'medium': 70, 'high': 95}
    },
    'Tomato___healthy': {
        'name': 'Healthy',
        'crop': 'Tomato',
        'symptoms': 'Green, vibrant leaves with no spots, discoloration, or wilting. Strong stem and normal growth.',
        'causes': 'N/A - Plant is healthy.',
        'prevention': 'Continue regular monitoring, balanced nutrition, and proper watering practices.',
        'organic_treatment': 'Maintain organic mulch and compost applications.',
        'chemical_treatment': 'No treatment needed.',
        'fertilizer': 'Balanced fertilizer (10-10-10) every 2-3 weeks during growing season.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Potato___Early_blight': {
        'name': 'Early Blight',
        'crop': 'Potato',
        'symptoms': 'Dark lesions with target rings on leaves. Tuber lesions are dark, sunken, and corky.',
        'causes': 'Alternaria solani fungus in warm, humid conditions.',
        'prevention': 'Certified seed potatoes, crop rotation, hill soil around plants.',
        'organic_treatment': 'Neem oil, copper spray, remove infected foliage.',
        'chemical_treatment': 'Azoxystrobin or chlorothalonil fungicides.',
        'fertilizer': 'Potassium-rich fertilizer to strengthen plant defenses.',
        'severity_map': {'low': 35, 'medium': 65, 'high': 85}
    },
    'Potato___Late_blight': {
        'name': 'Late Blight',
        'crop': 'Potato',
        'symptoms': 'Water-soaked lesions on leaves, white mold on undersides, brown rot on tubers.',
        'causes': 'Phytophthora infestans. Devastating in cool, wet conditions.',
        'prevention': 'Resistant varieties, proper hilling, avoid wet foliage, harvest before frost.',
        'organic_treatment': 'Copper fungicide, destroy infected plants.',
        'chemical_treatment': 'Metalaxyl, mancozeb, or cymoxanil fungicides.',
        'fertilizer': 'Balanced NPK with emphasis on potassium.',
        'severity_map': {'low': 40, 'medium': 75, 'high': 95}
    },
    'Potato___healthy': {
        'name': 'Healthy',
        'crop': 'Potato',
        'symptoms': 'Dark green foliage, vigorous growth, no lesions on leaves or stems.',
        'causes': 'N/A',
        'prevention': 'Regular hilling, balanced nutrition, pest monitoring.',
        'organic_treatment': 'Compost tea applications.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Low nitrogen, high potassium (5-10-10).',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Corn___Common_rust': {
        'name': 'Common Rust',
        'crop': 'Corn',
        'symptoms': 'Small, circular to elongated cinnamon-brown pustules on both leaf surfaces.',
        'causes': 'Puccinia sorghi fungus. Spread by wind-borne spores.',
        'prevention': 'Plant resistant hybrids, early planting, balanced fertility.',
        'organic_treatment': 'Sulfur dust, remove crop debris after harvest.',
        'chemical_treatment': 'Triazole fungicides if disease appears before tasseling.',
        'fertilizer': 'Adequate nitrogen for plant vigor, avoid excess.',
        'severity_map': {'low': 30, 'medium': 55, 'high': 80}
    },
    'Corn___Northern_Leaf_Blight': {
        'name': 'Northern Leaf Blight',
        'crop': 'Corn',
        'symptoms': 'Long, elliptical gray-green to tan lesions (1-6 inches) on leaves.',
        'causes': 'Exserohilum turcicum fungus in moderate temperatures with high humidity.',
        'prevention': 'Resistant varieties, crop rotation, tillage to bury residue.',
        'organic_treatment': 'Remove infected debris, crop rotation.',
        'chemical_treatment': 'Strobilurin or triazole fungicides at VT growth stage.',
        'fertilizer': 'Balanced NPK based on soil test results.',
        'severity_map': {'low': 35, 'medium': 60, 'high': 82}
    },
    'Corn___healthy': {
        'name': 'Healthy',
        'crop': 'Corn',
        'symptoms': 'Bright green leaves, strong stalks, normal tassel and silk development.',
        'causes': 'N/A',
        'prevention': 'Regular scouting, proper plant density, adequate irrigation.',
        'organic_treatment': 'Maintain soil health with cover crops.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Split nitrogen applications for optimal yield.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Pepper___Bacterial_spot': {
        'name': 'Bacterial Spot',
        'crop': 'Pepper',
        'symptoms': 'Small water-soaked spots on leaves turning brown. Fruit lesions are raised and scabby.',
        'causes': 'Xanthomonas bacteria spread by rain splash and contaminated tools.',
        'prevention': 'Disease-free transplants, drip irrigation, crop rotation.',
        'organic_treatment': 'Copper spray, remove infected plants.',
        'chemical_treatment': 'Copper hydroxide or streptomycin sprays.',
        'fertilizer': 'Calcium nitrate to prevent blossom end rot and strengthen tissue.',
        'severity_map': {'low': 30, 'medium': 58, 'high': 83}
    },
    'Pepper___healthy': {
        'name': 'Healthy',
        'crop': 'Pepper',
        'symptoms': 'Glossy green leaves, firm stems, normal flower and fruit development.',
        'causes': 'N/A',
        'prevention': 'Consistent watering, balanced nutrition, pest control.',
        'organic_treatment': 'Neem oil as preventive spray.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Balanced 10-10-10 with calcium supplement.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Apple___Apple_scab': {
        'name': 'Apple Scab',
        'crop': 'Apple',
        'symptoms': 'Olive-green to dark brown velvety spots on leaves and fruit. Leaf curling and premature drop.',
        'causes': 'Venturia inaequalis fungus. Thrives in cool, wet spring weather.',
        'prevention': 'Resistant varieties, prune for air circulation, remove fallen leaves.',
        'organic_treatment': 'Sulfur spray, lime sulfur dormant spray.',
        'chemical_treatment': 'Captan, myclobutanil, or dodine fungicides.',
        'fertilizer': 'Balanced orchard fertilizer in early spring.',
        'severity_map': {'low': 32, 'medium': 62, 'high': 87}
    },
    'Apple___healthy': {
        'name': 'Healthy',
        'crop': 'Apple',
        'symptoms': 'Dark green leaves, strong branch growth, clean fruit surface.',
        'causes': 'N/A',
        'prevention': 'Annual pruning, dormant oil spray, balanced nutrition.',
        'organic_treatment': 'Compost mulch around tree base.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Slow-release fruit tree fertilizer in spring.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Grape___Black_rot': {
        'name': 'Black Rot',
        'crop': 'Grape',
        'symptoms': 'Circular tan spots with dark borders on leaves. Fruit shrivels into hard black mummies.',
        'causes': 'Guignardia bidwellii fungus in warm, humid conditions.',
        'prevention': 'Remove mummified fruit, canopy management, fungicide program.',
        'organic_treatment': 'Copper spray, remove infected canes and fruit.',
        'chemical_treatment': 'Mancozeb or myclobutanil fungicide program.',
        'fertilizer': 'Low nitrogen to reduce lush growth susceptible to disease.',
        'severity_map': {'low': 33, 'medium': 63, 'high': 88}
    },
    'Grape___healthy': {
        'name': 'Healthy',
        'crop': 'Grape',
        'symptoms': 'Vibrant green leaves, healthy vine growth, clean grape clusters.',
        'causes': 'N/A',
        'prevention': 'Proper trellising, canopy thinning, regular monitoring.',
        'organic_treatment': 'Compost tea foliar spray.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Balanced vineyard nutrition program.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Rice___Bacterial_blight': {
        'name': 'Bacterial Blight',
        'crop': 'Rice',
        'symptoms': 'Water-soaked lesions on leaf tips turning yellow to white. Wilting of seedlings (kresek).',
        'causes': 'Xanthomonas oryzae bacteria in warm, humid conditions with standing water.',
        'prevention': 'Resistant varieties, balanced nitrogen, proper water management.',
        'organic_treatment': 'Neem cake application, field sanitation.',
        'chemical_treatment': 'Streptocycline or copper oxychloride spray.',
        'fertilizer': 'Split nitrogen application, avoid excess nitrogen.',
        'severity_map': {'low': 35, 'medium': 65, 'high': 90}
    },
    'Rice___healthy': {
        'name': 'Healthy',
        'crop': 'Rice',
        'symptoms': 'Deep green upright leaves, strong tillering, normal panicle development.',
        'causes': 'N/A',
        'prevention': 'Proper water management, balanced fertilization.',
        'organic_treatment': 'Green manure incorporation.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'NPK based on soil test, zinc supplement if deficient.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
    'Cotton___Bacterial_blight': {
        'name': 'Bacterial Blight',
        'crop': 'Cotton',
        'symptoms': 'Angular water-soaked spots on leaves turning brown. Boll rot in severe cases.',
        'causes': 'Xanthomonas citri bacteria spread by rain and irrigation water.',
        'prevention': 'Acid-delinted seed, crop rotation, avoid overhead irrigation.',
        'organic_treatment': 'Copper fungicide, field sanitation.',
        'chemical_treatment': 'Streptomycin or copper-based bactericides.',
        'fertilizer': 'Balanced NPK with potassium for disease resistance.',
        'severity_map': {'low': 30, 'medium': 60, 'high': 85}
    },
    'Cotton___healthy': {
        'name': 'Healthy',
        'crop': 'Cotton',
        'symptoms': 'Dark green leaves, normal square and boll development, no angular lesions.',
        'causes': 'N/A',
        'prevention': 'IPM practices, proper plant spacing, pest monitoring.',
        'organic_treatment': 'Neem-based pest management.',
        'chemical_treatment': 'None required.',
        'fertilizer': 'Split nitrogen application with adequate potassium.',
        'severity_map': {'low': 0, 'medium': 0, 'high': 0}
    },
}


def get_disease_info(class_name):
    """Get disease information by class name."""
    if class_name in DISEASE_INFO:
        return DISEASE_INFO[class_name]

    # Parse class name for unknown diseases
    parts = class_name.split('___')
    crop = parts[0] if parts else 'Unknown'
    disease = parts[1].replace('_', ' ') if len(parts) > 1 else 'Unknown'

    return {
        'name': disease,
        'crop': crop,
        'symptoms': f'Common symptoms associated with {disease} on {crop} plants.',
        'causes': f'Various environmental and pathogenic factors affecting {crop}.',
        'prevention': 'Regular monitoring, crop rotation, and proper sanitation practices.',
        'organic_treatment': 'Neem oil, copper-based sprays, and biological controls.',
        'chemical_treatment': 'Consult local agricultural extension for recommended fungicides.',
        'fertilizer': 'Balanced NPK fertilizer based on soil test results.',
        'severity_map': {'low': 30, 'medium': 60, 'high': 85}
    }


def get_severity(confidence, disease_name):
    """Determine severity level based on confidence and disease type."""
    if 'healthy' in disease_name.lower():
        return 'None'

    if confidence >= 85:
        return 'High'
    elif confidence >= 60:
        return 'Medium'
    else:
        return 'Low'


def get_recommendations(disease_info, severity, weather_recs=None):
    """Generate actionable recommendations."""
    recs = []

    if severity == 'High':
        recs.append('Immediate action required. Isolate affected plants and apply treatment within 24 hours.')
    elif severity == 'Medium':
        recs.append('Monitor closely and begin preventive treatment within 48 hours.')
    elif severity == 'Low':
        recs.append('Continue regular monitoring. Apply preventive measures as needed.')
    else:
        recs.append('Maintain current care practices. Schedule weekly health checks.')

    if disease_info.get('prevention'):
        recs.append(f"Prevention: {disease_info['prevention'][:150]}...")

    if weather_recs:
        for wr in weather_recs[:2]:
            recs.append(wr.get('message', ''))

    return recs
