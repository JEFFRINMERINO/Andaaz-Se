// Display metadata lives outside the shared recipe schema.
const examples = [
  ['murgh', 'Butter Chicken', 'hi-IN', 'Maa', 9609844,
    'दही, मिर्च और नमक में चिकन को लगाकर रख दो। फिर भून लो। मक्खन में अदरक, लहसुन और टमाटर पकाकर पीस लो। चिकन डालो और अच्छी तरह पकाओ। ऊपर से थोड़ी मलाई और कसूरी मेथी डालना।',
    ['Chicken', 'Yoghurt', 'Chilli', 'Salt', 'Butter', 'Ginger', 'Garlic', 'Tomatoes', 'Cream', 'Dried fenugreek'],
    ['Marinate the chicken in yoghurt, chilli and salt, then brown it.', 'Cook ginger, garlic and tomatoes in butter and blend until smooth.', 'Return the chicken to the sauce and cook through. Finish with a little cream and dried fenugreek.']],
  ['dosai', 'Masala Dosa', 'ta-IN', 'Paati', 12392915,
    'கடுகு தாளித்து வெங்காயம், பச்சை மிளகாய், மஞ்சள் தூள் சேர்த்து வதக்கு. வேக வைத்த உருளைக்கிழங்கை மசித்து உப்பு சேர்த்துக் கிளறு. மாவை மெல்லிய தோசையாக ஊற்றி எண்ணெய் விடு. முறுகியதும் மசாலா வைத்து மடி.',
    ['Dosa batter', 'Potatoes', 'Onion', 'Green chilli', 'Mustard seeds', 'Turmeric', 'Salt', 'Oil'],
    ['Temper the mustard seeds and sauté the onion, chilli and turmeric.', 'Mash the boiled potatoes, add salt and stir into the onions.', 'Spread the batter thinly and drizzle with oil. Once crisp, fill with potato masala and fold.']],
  ['biryani', 'Chicken Biryani', 'te-IN', 'Amma', 9609869,
    'చికెన్‌కి పెరుగు, అల్లం వెల్లుల్లి, కారం, ఉప్పు పట్టించు. నెయ్యిలో ఉల్లిపాయలు వేయించి చికెన్ వేసి ఉడికించు. సగం ఉడికిన బాస్మతి బియ్యం పొరగా వేసి పుదీనా చల్లి మూత పెట్టి చిన్న మంట మీద పూర్తిగా ఉడికించు.',
    ['Chicken', 'Yoghurt', 'Ginger', 'Garlic', 'Chilli powder', 'Salt', 'Ghee', 'Onions', 'Basmati rice', 'Mint'],
    ['Marinate the chicken in yoghurt, ginger, garlic, chilli powder and salt.', 'Fry onions in ghee, then add and cook the chicken.', 'Layer with parboiled basmati rice and mint. Cover and cook over low heat until fully cooked.']],
  ['jamun', 'Gulab Jamun', 'hi-IN', 'Nani', 11887844,
    'चीनी और पानी की चाशनी बनाकर इलायची डालो। खोया और थोड़ा मैदा मिलाकर मुलायम गोलियाँ बनाओ। धीमी आँच पर घी में सुनहरा तलो और गुनगुनी चाशनी में भिगो दो।',
    ['Sugar', 'Water', 'Cardamom', 'Khoya', 'Plain flour', 'Ghee'],
    ['Simmer sugar and water into a syrup and add cardamom.', 'Combine khoya with a little flour and roll into smooth balls.', 'Fry slowly in ghee until golden and soak in warm syrup.']],
]

export const samples = examples.map(([id, recipe_name, original_language, cook, photo, original_transcript, ingredients, steps]) => ({
  cook, photo: '/photos/' + photo + '.webp', sample: true,
  recipe: {
    recipe_id: 'sample-' + id, recipe_name, original_language, original_transcript,
    translated_transcript: null, audio_reference: null, processing_status: 'draft',
    ingredients: ingredients.map(name => ({ name, quantity: null, unit: null, is_approximate: false })),
    steps: steps.map((instruction, index) => ({ step_number: index + 1, instruction })),
  },
}))
