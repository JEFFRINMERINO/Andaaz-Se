# Andaaz Se — Food Photography Sources & Licensing

All food photographs are stored locally as compressed WebP assets under `frontend/public/images/` and referenced via `image_url` and `image_source` on each recipe record. Large binary image files are never embedded inside `recipes.json` or DynamoDB.

## Summary

- **Total attributed static photographs**: `110` (108 unique curated recipe photographs + `hero-feast.webp` + `fallback-plate.webp`)
- **Curated recipe image coverage**: `108 / 108` (`100%`)
- **Non-curated / legacy recipes without an uploaded photo**: `4` (using `/images/fallback-plate.webp`; no family contribution photos are fabricated)
- **User family recipe uploads**: Compressed to WebP (max width `1200px`) via `POST /api/recipes/upload-image`, stored privately in S3 (`recipe-images/...`) with local cache fallback and authenticated `/api/recipes/images/{image_id}` access enforcement.

## License Breakdown

| License | Count |
|---|---:|
| CC BY-SA 4.0 | 72 |
| CC BY-SA 2.0 | 9 |
| CC BY-SA 3.0 | 8 |
| CC0 | 7 |
| CC BY 2.0 | 4 |
| CC BY 3.0 | 4 |
| Public domain | 4 |
| CC BY 1.0 | 1 |
| Original generated artwork for Andaaz Se | 1 |

## Complete Attribution Registry

Machine-readable registry: [image_attribution.json](file:///D:/AI_PROJECTS/Andaaz-Se/backend/datasets/image_attribution.json)

| ID | Dish / Asset | Local WebP | Source | License | Author | Commons / Reference |
|---|---|---|---|---|---|---|
| `cur_si_bf_01` | Masala Dosa | `/images/recipes/cur_si_bf_01.webp` | `generated_original` | Original generated artwork for Andaaz Se | Andaaz Se AI Image Generator | Original asset |
| `hero-feast` | hero | `/images/hero-feast.webp` | `wikimedia_commons` | CC BY 2.0 | GracinhaMarco Abundo | [File:Vegetarian Curry.jpeg](https://commons.wikimedia.org/wiki/File:Vegetarian_Curry.jpeg) |
| `fallback-plate` | fallback | `/images/fallback-plate.webp` | `wikimedia_commons` | CC0 | Daderot | [File:Potatoes, chickpeas, and onions in tomato sauce with Indian spices - Massachusetts.jpg](https://commons.wikimedia.org/wiki/File:Potatoes,_chickpeas,_and_onions_in_tomato_sauce_with_Indian_spices_-_Massachusetts.jpg) |
| `cur_si_bf_02` | இட்லி | `/images/recipes/cur_si_bf_02.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Soumya dey at English Wikipedia | [File:Idli Sambar.JPG](https://commons.wikimedia.org/wiki/File:Idli_Sambar.JPG) |
| `cur_si_bf_03` | Ven Pongal | `/images/recipes/cur_si_bf_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Shafana jasmine | [File:Ven pongal with sambar and chutney.jpg](https://commons.wikimedia.org/wiki/File:Ven_pongal_with_sambar_and_chutney.jpg) |
| `cur_si_ln_01` | காய்கறி சாம்பார் | `/images/recipes/cur_si_ln_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Kalaiselvi Murugesan | [File:Pumpkin sambar.JPG](https://commons.wikimedia.org/wiki/File:Pumpkin_sambar.JPG) |
| `cur_si_ln_02` | Kerala Avial | `/images/recipes/cur_si_ln_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Samphotography | [File:Ayiyal.jpg](https://commons.wikimedia.org/wiki/File:Ayiyal.jpg) |
| `cur_si_ln_03` | Andhra Chicken Curry | `/images/recipes/cur_si_ln_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | M N Swarna | [File:Chettinad_Chicken_Fry-Home-AndhraPradesh-005.jpg](https://commons.wikimedia.org/wiki/File:Chettinad_Chicken_Fry-Home-AndhraPradesh-005.jpg) |
| `cur_si_dn_01` | Appam with Coconut Stew | `/images/recipes/cur_si_dn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | VinPrasad | [File:Appam - அப்பம்.jpg](https://commons.wikimedia.org/wiki/File:Appam_-_%E0%AE%85%E0%AE%AA%E0%AF%8D%E0%AE%AA%E0%AE%AE%E0%AF%8D.jpg) |
| `cur_si_dn_02` | Malabar Parotta and Salna | `/images/recipes/cur_si_dn_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Praveen | [File:Malabar Porotta (cropped).jpg](https://commons.wikimedia.org/wiki/File:Malabar_Porotta_(cropped).jpg) |
| `cur_si_dn_03` | தக்காளி ரசம் | `/images/recipes/cur_si_dn_03.webp` | `wikimedia_commons` | Public domain | Miansari66 | [File:Rasam.JPG](https://commons.wikimedia.org/wiki/File:Rasam.JPG) |
| `cur_si_sn_01` | Medu Vada | `/images/recipes/cur_si_sn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Lubnakarim06 | [File:Medu Vada.JPG](https://commons.wikimedia.org/wiki/File:Medu_Vada.JPG) |
| `cur_si_sn_02` | Punugulu | `/images/recipes/cur_si_sn_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Balajijagadesh | [File:Punugulu1.JPG](https://commons.wikimedia.org/wiki/File:Punugulu1.JPG) |
| `cur_si_sn_03` | மசால் வடை | `/images/recipes/cur_si_sn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Vis M | [File:Uzhunnu Vada and Parippu Vada.jpg](https://commons.wikimedia.org/wiki/File:Uzhunnu_Vada_and_Parippu_Vada.jpg) |
| `cur_si_sw_01` | சர்க்கரை பொங்கல் | `/images/recipes/cur_si_sw_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Saral Shots | [File:Pongal fest.jpg](https://commons.wikimedia.org/wiki/File:Pongal_fest.jpg) |
| `cur_si_sw_02` | Mysore Pak | `/images/recipes/cur_si_sw_02.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Charles Haynes | [File:Mysore pak.jpg](https://commons.wikimedia.org/wiki/File:Mysore_pak.jpg) |
| `cur_si_sw_03` | Ada Pradhaman | `/images/recipes/cur_si_sw_03.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Noble P. Abraham (നോബിൾ പി. ഏബ്രഹാം) | [File:അടപ്രഥമൻ.JPG](https://commons.wikimedia.org/wiki/File:%E0%B4%85%E0%B4%9F%E0%B4%AA%E0%B5%8D%E0%B4%B0%E0%B4%A5%E0%B4%AE%E0%B5%BB.JPG) |
| `cur_si_bv_01` | South Indian Filter Coffee | `/images/recipes/cur_si_bv_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Vallari.a | [File:Filter kaapi.JPG](https://commons.wikimedia.org/wiki/File:Filter_kaapi.JPG) |
| `cur_si_bv_02` | பானகம் | `/images/recipes/cur_si_bv_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Nithyasrm | [File:Panagam picture.JPG](https://commons.wikimedia.org/wiki/File:Panagam_picture.JPG) |
| `cur_si_bv_03` | Neer Mor | `/images/recipes/cur_si_bv_03.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Nitin | [File:Mint lassi.jpg](https://commons.wikimedia.org/wiki/File:Mint_lassi.jpg) |
| `cur_si_pk_01` | Avakaya Mango Pickle | `/images/recipes/cur_si_pk_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | BHAVAPRIYA J U | [File:Mango pickle2.jpg](https://commons.wikimedia.org/wiki/File:Mango_pickle2.jpg) |
| `cur_si_pk_02` | எலுமிச்சை ஊறுகாய் | `/images/recipes/cur_si_pk_02.webp` | `wikimedia_commons` | Public domain | Webaware | [File:Lemon_Pickle.jpg](https://commons.wikimedia.org/wiki/File:Lemon_Pickle.jpg) |
| `cur_si_pk_03` | Nellikai Pickle | `/images/recipes/cur_si_pk_03.webp` | `wikimedia_commons` | Public domain | MrAngryEyes at English Wikipedia | [File:Mangopickle.jpg](https://commons.wikimedia.org/wiki/File:Mangopickle.jpg) |
| `cur_si_ch_01` | தேங்காய் சட்னி | `/images/recipes/cur_si_ch_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Mailz2kumar | [File:Coconut Chutney - Home Made.JPG](https://commons.wikimedia.org/wiki/File:Coconut_Chutney_-_Home_Made.JPG) |
| `cur_si_ch_02` | Andhra Gongura Chutney | `/images/recipes/cur_si_ch_02.webp` | `wikimedia_commons` | CC BY 2.0 | PriyaBooks | [File:Vegetarian Andhra Meal.jpg](https://commons.wikimedia.org/wiki/File:Vegetarian_Andhra_Meal.jpg) |
| `cur_si_ch_03` | Allam Pachadi | `/images/recipes/cur_si_ch_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Manojk | [File:Mango Ginger Chammanthi by Manoj Karingamadathil.jpg](https://commons.wikimedia.org/wiki/File:Mango_Ginger_Chammanthi_by_Manoj_Karingamadathil.jpg) |
| `cur_si_fs_01` | Pulihora | `/images/recipes/cur_si_fs_01.webp` | `wikimedia_commons` | CC BY-SA 3.0 | KALX999 | [File:Pulihara.JPG](https://commons.wikimedia.org/wiki/File:Pulihara.JPG) |
| `cur_si_fs_02` | கொழுக்கட்டை | `/images/recipes/cur_si_fs_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | The9Man | [File:Kozhukkatta-shraddha.jpg](https://commons.wikimedia.org/wiki/File:Kozhukkatta-shraddha.jpg) |
| `cur_si_fs_03` | Obbattu | `/images/recipes/cur_si_fs_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rambhade | [File:Puran Poli.jpg](https://commons.wikimedia.org/wiki/File:Puran_Poli.jpg) |
| `cur_ni_bf_01` | आलू का पराठा | `/images/recipes/cur_ni_bf_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Nithyasrm | [File:Triangle paratha (cropped).JPG](https://commons.wikimedia.org/wiki/File:Triangle_paratha_(cropped).JPG) |
| `cur_ni_bf_02` | Chole Bhature | `/images/recipes/cur_ni_bf_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Dheerajk88 | [File:Chole Bhature from Nagpur.JPG](https://commons.wikimedia.org/wiki/File:Chole_Bhature_from_Nagpur.JPG) |
| `cur_ni_bf_03` | Bedmi Poori and Aloo Sabzi | `/images/recipes/cur_ni_bf_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Vidyascooking | [File:Fluffy Poori (cropped).JPG](https://commons.wikimedia.org/wiki/File:Fluffy_Poori_(cropped).JPG) |
| `cur_ni_ln_01` | दाल तड़का | `/images/recipes/cur_ni_ln_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | AugustineKajur | [File:Dal Tadka-Delhi.jpg](https://commons.wikimedia.org/wiki/File:Dal_Tadka-Delhi.jpg) |
| `cur_ni_ln_02` | Rajma Chawal | `/images/recipes/cur_ni_ln_02.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Gaurav Nemade | [File:Rajma Masala (32081557778).jpg](https://commons.wikimedia.org/wiki/File:Rajma_Masala_(32081557778).jpg) |
| `cur_ni_ln_03` | Kadhi Pakora | `/images/recipes/cur_ni_ln_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Ams4wiki | [File:Kadhi Pakora.jpg](https://commons.wikimedia.org/wiki/File:Kadhi_Pakora.jpg) |
| `cur_ni_dn_01` | Palak Paneer | `/images/recipes/cur_ni_dn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Lopanayak | [File:Palakpaneer Rayagada Odisha 0009.jpg](https://commons.wikimedia.org/wiki/File:Palakpaneer_Rayagada_Odisha_0009.jpg) |
| `cur_ni_dn_02` | रोहन जोश स्टाइल मटन करी | `/images/recipes/cur_ni_dn_02.webp` | `wikimedia_commons` | CC BY 3.0 | Spice Eats | [File:Rogan Josh Kashmiri.jpg](https://commons.wikimedia.org/wiki/File:Rogan_Josh_Kashmiri.jpg) |
| `cur_ni_dn_03` | Butter Chicken | `/images/recipes/cur_ni_dn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Yuvraj Singh 97 | [File:Butter_Chicken_&_Butter_Naan_-_Home_-_Chandigarh_-_India_-_0006.jpg](https://commons.wikimedia.org/wiki/File:Butter_Chicken_%26_Butter_Naan_-_Home_-_Chandigarh_-_India_-_0006.jpg) |
| `cur_ni_sn_01` | Punjabi Samosa | `/images/recipes/cur_ni_sn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Moheen Reeyad | [File:Samosas, snack food at Wikipedia's 16th Birthday celebration in Chittagong (01).jpg](https://commons.wikimedia.org/wiki/File:Samosas,_snack_food_at_Wikipedia%27s_16th_Birthday_celebration_in_Chittagong_(01).jpg) |
| `cur_ni_sn_02` | Aloo Tikki Chaat | `/images/recipes/cur_ni_sn_02.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Raveesh Vyas from [Ahmedabad, Noida], India | [File:Aloo Tikki served with chutneys.jpg](https://commons.wikimedia.org/wiki/File:Aloo_Tikki_served_with_chutneys.jpg) |
| `cur_ni_sn_03` | दही भल्ला | `/images/recipes/cur_ni_sn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Akshay Sanjay Agrawal | [File:Dahi bhalla or dahi wada or dahi bada.PNG](https://commons.wikimedia.org/wiki/File:Dahi_bhalla_or_dahi_wada_or_dahi_bada.PNG) |
| `cur_ni_sw_01` | गाजर का हलवा | `/images/recipes/cur_ni_sw_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | AmanAgrahari01 | [File:Cuisine (268) 44.jpg](https://commons.wikimedia.org/wiki/File:Cuisine_(268)_44.jpg) |
| `cur_ni_sw_02` | Gulab Jamun | `/images/recipes/cur_ni_sw_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Sapra5379 | [File:Gulab-jamun-wallpaper-1.jpg](https://commons.wikimedia.org/wiki/File:Gulab-jamun-wallpaper-1.jpg) |
| `cur_ni_sw_03` | Rice Kheer | `/images/recipes/cur_ni_sw_03.webp` | `wikimedia_commons` | CC BY-SA 2.0 | stu spivack | [File:Kheer.jpg](https://commons.wikimedia.org/wiki/File:Kheer.jpg) |
| `cur_ni_bv_01` | Punjabi Sweet Lassi | `/images/recipes/cur_ni_bv_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Raksanand | [File:Salt lassi.jpg](https://commons.wikimedia.org/wiki/File:Salt_lassi.jpg) |
| `cur_ni_bv_02` | मसाला चाय | `/images/recipes/cur_ni_bv_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Dadhichbittu007 | [File:Chai In Sakora.jpg](https://commons.wikimedia.org/wiki/File:Chai_In_Sakora.jpg) |
| `cur_ni_bv_03` | Aam Panna | `/images/recipes/cur_ni_bv_03.webp` | `wikimedia_commons` | CC0 | Miansari66 | [File:Keri Ka Sharbat.JPG](https://commons.wikimedia.org/wiki/File:Keri_Ka_Sharbat.JPG) |
| `cur_ni_pk_01` | Punjabi Aam Ka Achar | `/images/recipes/cur_ni_pk_01.webp` | `wikimedia_commons` | CC0 | Billjones94 | [File:Gujarati sweet and spicy mango pickle, photo taken on January 14, 2024.jpg](https://commons.wikimedia.org/wiki/File:Gujarati_sweet_and_spicy_mango_pickle,_photo_taken_on_January_14,_2024.jpg) |
| `cur_ni_pk_02` | गाजर मूली का अचार | `/images/recipes/cur_ni_pk_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Raimond Spekking | [File:Mixed Pickles (9370-72).jpg](https://commons.wikimedia.org/wiki/File:Mixed_Pickles_(9370-72).jpg) |
| `cur_ni_pk_03` | Stuffed Red Chilli Pickle | `/images/recipes/cur_ni_pk_03.webp` | `wikimedia_commons` | CC0 | Dinesh Chaubey | [File:Ripened red stuffed chilli pickle - Banaras Lal Bharwamirch Aachaar.jpg](https://commons.wikimedia.org/wiki/File:Ripened_red_stuffed_chilli_pickle_-_Banaras_Lal_Bharwamirch_Aachaar.jpg) |
| `cur_ni_ch_01` | Pudina Dhaniya Chutney | `/images/recipes/cur_ni_ch_01.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Charles Haynes | [File:Chutneykarnataka.jpg](https://commons.wikimedia.org/wiki/File:Chutneykarnataka.jpg) |
| `cur_ni_ch_02` | इमली की मीठी चटनी | `/images/recipes/cur_ni_ch_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Sarkar Sayantan | [File:Kul-Sweet Potato-Aubergine-Bori Chutney - 2.jpg](https://commons.wikimedia.org/wiki/File:Kul-Sweet_Potato-Aubergine-Bori_Chutney_-_2.jpg) |
| `cur_ni_ch_03` | Rajasthani Lehsun Chutney | `/images/recipes/cur_ni_ch_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Nithyasrm | [File:South_Indian_garlic_chutney.png](https://commons.wikimedia.org/wiki/File:South_Indian_garlic_chutney.png) |
| `cur_ni_fs_01` | Gujiya | `/images/recipes/cur_ni_fs_01.webp` | `wikimedia_commons` | CC BY 3.0 | Sanjeevdwivedi | [File:Gujhia.JPG](https://commons.wikimedia.org/wiki/File:Gujhia.JPG) |
| `cur_ni_fs_02` | थंडाई | `/images/recipes/cur_ni_fs_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Aparna Balasubramanian | [File:Thandai (Spiced Indian Milk Drink).JPG](https://commons.wikimedia.org/wiki/File:Thandai_(Spiced_Indian_Milk_Drink).JPG) |
| `cur_ni_fs_03` | Pindi Chana | `/images/recipes/cur_ni_fs_03.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Simon Law (sfllaw) from Montréal, QC, Canada | [File:Chana masala.jpg](https://commons.wikimedia.org/wiki/File:Chana_masala.jpg) |
| `cur_ei_bf_01` | Luchi and Cholar Dal | `/images/recipes/cur_ei_bf_01.webp` | `wikimedia_commons` | CC BY 3.0 | Biswarup Ganguly | [File:Puri - Digha - East Midnapore - 2015-05-03 9778.JPG](https://commons.wikimedia.org/wiki/File:Puri_-_Digha_-_East_Midnapore_-_2015-05-03_9778.JPG) |
| `cur_ei_bf_02` | Chire Bhaja Poha | `/images/recipes/cur_ei_bf_02.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Sanjay Acharya, aka Sanjay ach at en.wikipedia | [File:Poha.jpg](https://commons.wikimedia.org/wiki/File:Poha.jpg) |
| `cur_ei_bf_03` | लिट्टी चोखा | `/images/recipes/cur_ei_bf_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Eddie Stann | [File:Litti Chokha 2.jpg](https://commons.wikimedia.org/wiki/File:Litti_Chokha_2.jpg) |
| `cur_ei_ln_01` | Shorshe Ilish | `/images/recipes/cur_ei_ln_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | রিজওয়ান আহমেদ | [File:ঐতিহ্যবাহী সর্ষে ইলিশ.jpg](https://commons.wikimedia.org/wiki/File:%E0%A6%90%E0%A6%A4%E0%A6%BF%E0%A6%B9%E0%A7%8D%E0%A6%AF%E0%A6%AC%E0%A6%BE%E0%A6%B9%E0%A7%80_%E0%A6%B8%E0%A6%B0%E0%A7%8D%E0%A6%B7%E0%A7%87_%E0%A6%87%E0%A6%B2%E0%A6%BF%E0%A6%B6.jpg) |
| `cur_ei_ln_02` | Aloo Posto | `/images/recipes/cur_ei_ln_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | SDBeast | [File:Aloo Posto.jpg](https://commons.wikimedia.org/wiki/File:Aloo_Posto.jpg) |
| `cur_ei_ln_03` | Odia Dalma | `/images/recipes/cur_ei_ln_03.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Swetapadma07 | [File:Traditional Odial Lunch Thali.jpg](https://commons.wikimedia.org/wiki/File:Traditional_Odial_Lunch_Thali.jpg) |
| `cur_ei_dn_01` | Kosha Mangsho | `/images/recipes/cur_ei_dn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Kajori.p | [File:Bengali Mutton Curry.JPG](https://commons.wikimedia.org/wiki/File:Bengali_Mutton_Curry.JPG) |
| `cur_ei_dn_02` | Chingri Malai Curry | `/images/recipes/cur_ei_dn_02.webp` | `wikimedia_commons` | CC BY-SA 2.0 | cyclonebill from Copenhagen, Denmark | [File:Grøntsager og tigerrejer i rød karry (4477230448).jpg](https://commons.wikimedia.org/wiki/File:Gr%C3%B8ntsager_og_tigerrejer_i_r%C3%B8d_karry_(4477230448).jpg) |
| `cur_ei_dn_03` | Dhokar Dalna | `/images/recipes/cur_ei_dn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Marajozkee | [File:Bengali vegetarian thali.jpg](https://commons.wikimedia.org/wiki/File:Bengali_vegetarian_thali.jpg) |
| `cur_ei_sn_01` | Jhal Muri | `/images/recipes/cur_ei_sn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Johirpro | [File:ঢাকার ফুটপাতের ঝালমুড়ি.jpg](https://commons.wikimedia.org/wiki/File:%E0%A6%A2%E0%A6%BE%E0%A6%95%E0%A6%BE%E0%A6%B0_%E0%A6%AB%E0%A7%81%E0%A6%9F%E0%A6%AA%E0%A6%BE%E0%A6%A4%E0%A7%87%E0%A6%B0_%E0%A6%9D%E0%A6%BE%E0%A6%B2%E0%A6%AE%E0%A7%81%E0%A6%A1%E0%A6%BC%E0%A6%BF.jpg) |
| `cur_ei_sn_02` | Beguni | `/images/recipes/cur_ei_sn_02.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Ferdous | [File:Beguni.jpg](https://commons.wikimedia.org/wiki/File:Beguni.jpg) |
| `cur_ei_sn_03` | Peera Ghugni | `/images/recipes/cur_ei_sn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Notoutofthebox | [File:Ghugni.jpg](https://commons.wikimedia.org/wiki/File:Ghugni.jpg) |
| `cur_ei_sw_01` | Rasgulla | `/images/recipes/cur_ei_sw_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Prianxi | [File:Bengali Sponge Roshogolla in date palm jaggery syrup.jpg](https://commons.wikimedia.org/wiki/File:Bengali_Sponge_Roshogolla_in_date_palm_jaggery_syrup.jpg) |
| `cur_ei_sw_02` | Sandesh | `/images/recipes/cur_ei_sw_02.webp` | `wikimedia_commons` | CC0 | Miansari66 | [File:Sandesh 3.jpg](https://commons.wikimedia.org/wiki/File:Sandesh_3.jpg) |
| `cur_ei_sw_03` | Chhena Poda | `/images/recipes/cur_ei_sw_03.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Subhahish Panigahi | [File:Chenapoda.jpg](https://commons.wikimedia.org/wiki/File:Chenapoda.jpg) |
| `cur_ei_bv_01` | Aam Pora Shorbot | `/images/recipes/cur_ei_bv_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rahul Patil | [File:Aam Panna (Kairi cha Panha).JPG](https://commons.wikimedia.org/wiki/File:Aam_Panna_(Kairi_cha_Panha).JPG) |
| `cur_ei_bv_02` | Gondhoraj Ghol | `/images/recipes/cur_ei_bv_02.webp` | `wikimedia_commons` | Public domain | Mowglee | [File:Mattha.jpg](https://commons.wikimedia.org/wiki/File:Mattha.jpg) |
| `cur_ei_bv_03` | सत्तू का नमकीन शरबत | `/images/recipes/cur_ei_bv_03.webp` | `wikimedia_commons` | CC0 | Miansari66 | [File:Jal_Jeera.JPG](https://commons.wikimedia.org/wiki/File:Jal_Jeera.JPG) |
| `cur_ei_pk_01` | Aamer Achar | `/images/recipes/cur_ei_pk_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Bhaskaranaidu | [File:Aavakaaya...Mango pickle and its container.JPG](https://commons.wikimedia.org/wiki/File:Aavakaaya...Mango_pickle_and_its_container.JPG) |
| `cur_ei_pk_02` | Kuler Achar | `/images/recipes/cur_ei_pk_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Suyash.dwivedi | [File:Chilli_pickle_in_a_plate_2.jpg](https://commons.wikimedia.org/wiki/File:Chilli_pickle_in_a_plate_2.jpg) |
| `cur_ei_pk_03` | Tetuler Achar | `/images/recipes/cur_ei_pk_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Suditree | [File:Indian pickles.jpg](https://commons.wikimedia.org/wiki/File:Indian_pickles.jpg) |
| `cur_ei_ch_01` | Tomato Khejur Chutney | `/images/recipes/cur_ei_ch_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Shashimangu | [File:Tomato_Chutney.jpg](https://commons.wikimedia.org/wiki/File:Tomato_Chutney.jpg) |
| `cur_ei_ch_02` | Kancha Aam Chutney | `/images/recipes/cur_ei_ch_02.webp` | `wikimedia_commons` | CC BY 3.0 | Biswarup Ganguly | [File:Unripe Mango Chutney - Kolkata 2011-02-23 1714.JPG](https://commons.wikimedia.org/wiki/File:Unripe_Mango_Chutney_-_Kolkata_2011-02-23_1714.JPG) |
| `cur_ei_ch_03` | Assamese Til Chutney | `/images/recipes/cur_ei_ch_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Dev Jadiya | [File:Indian hotel breakfast plate with poha, puri, chole masala, bonda, and coconut chutney in Kochi, India 01.jpg](https://commons.wikimedia.org/wiki/File:Indian_hotel_breakfast_plate_with_poha,_puri,_chole_masala,_bonda,_and_coconut_chutney_in_Kochi,_India_01.jpg) |
| `cur_ei_fs_01` | Patishapta Pitha | `/images/recipes/cur_ei_fs_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Indrajit Das | [File:Patishapta with Kheer 04.jpg](https://commons.wikimedia.org/wiki/File:Patishapta_with_Kheer_04.jpg) |
| `cur_ei_fs_02` | Basanti Pulao | `/images/recipes/cur_ei_fs_02.webp` | `wikimedia_commons` | CC0 | Iamnazmussakib | [File:Basanti Pulao.jpg](https://commons.wikimedia.org/wiki/File:Basanti_Pulao.jpg) |
| `cur_ei_fs_03` | Khichuri Bhog | `/images/recipes/cur_ei_fs_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rpande | [File:Dall Khichdi.jpg](https://commons.wikimedia.org/wiki/File:Dall_Khichdi.jpg) |
| `cur_wi_bf_01` | Kanda Poha | `/images/recipes/cur_wi_bf_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Mahi Gajwani | [File:Kanda Poha-Diu-DSC003.jpg](https://commons.wikimedia.org/wiki/File:Kanda_Poha-Diu-DSC003.jpg) |
| `cur_wi_bf_02` | Methi Thepla | `/images/recipes/cur_wi_bf_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rocky231293 | [File:Thepla main.jpg](https://commons.wikimedia.org/wiki/File:Thepla_main.jpg) |
| `cur_wi_bf_03` | Misal Pav | `/images/recipes/cur_wi_bf_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Ankushkr2020 | [File:Kolhapuri Misal Pav.jpg](https://commons.wikimedia.org/wiki/File:Kolhapuri_Misal_Pav.jpg) |
| `cur_wi_ln_01` | Gujarati Dal | `/images/recipes/cur_wi_ln_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Bheem3 | [File:Gujrati Thali.jpg](https://commons.wikimedia.org/wiki/File:Gujrati_Thali.jpg) |
| `cur_wi_ln_02` | दाल बाटी चूरमा | `/images/recipes/cur_wi_ln_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Niranjan.gohane | [File:DalBati.jpg](https://commons.wikimedia.org/wiki/File:DalBati.jpg) |
| `cur_wi_ln_03` | Goan Fish Curry | `/images/recipes/cur_wi_ln_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Fredericknoronha | [File:Fish-curry-rice, Goan-style 01.jpg](https://commons.wikimedia.org/wiki/File:Fish-curry-rice,_Goan-style_01.jpg) |
| `cur_wi_dn_01` | Undhiyu | `/images/recipes/cur_wi_dn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Jatan1992 | [File:Undhiyu.jpg](https://commons.wikimedia.org/wiki/File:Undhiyu.jpg) |
| `cur_wi_dn_02` | Pithla Bhakri | `/images/recipes/cur_wi_dn_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Hemal0105 | [File:Bhakri 1.jpg](https://commons.wikimedia.org/wiki/File:Bhakri_1.jpg) |
| `cur_wi_dn_03` | Gatte Ki Sabzi | `/images/recipes/cur_wi_dn_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Kanikatwl | [File:Gatte ki sabzi served with aamras and garlic chutney.jpg](https://commons.wikimedia.org/wiki/File:Gatte_ki_sabzi_served_with_aamras_and_garlic_chutney.jpg) |
| `cur_wi_sn_01` | Khaman Dhokla | `/images/recipes/cur_wi_sn_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Devmanoj | [File:SPECIAL_SURATI_KHAMAN.jpg](https://commons.wikimedia.org/wiki/File:SPECIAL_SURATI_KHAMAN.jpg) |
| `cur_wi_sn_02` | Vada Pav | `/images/recipes/cur_wi_sn_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rutvi Mistry | [File:Vada Pav-Indian street food.JPG](https://commons.wikimedia.org/wiki/File:Vada_Pav-Indian_street_food.JPG) |
| `cur_wi_sn_03` | Khandvi | `/images/recipes/cur_wi_sn_03.webp` | `wikimedia_commons` | CC BY-SA 2.0 | Devika | [File:Khandvi (10497367994).jpg](https://commons.wikimedia.org/wiki/File:Khandvi_(10497367994).jpg) |
| `cur_wi_sw_01` | Mohanthal | `/images/recipes/cur_wi_sw_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Dkgohil | [File:Mohanthal1.jpg](https://commons.wikimedia.org/wiki/File:Mohanthal1.jpg) |
| `cur_wi_sw_02` | Shrikhand | `/images/recipes/cur_wi_sw_02.webp` | `wikimedia_commons` | CC BY-SA 3.0 | Secretlondon | [File:Shrikhand london kastoori.jpg](https://commons.wikimedia.org/wiki/File:Shrikhand_london_kastoori.jpg) |
| `cur_wi_sw_03` | Goan Bebinca | `/images/recipes/cur_wi_sw_03.webp` | `wikimedia_commons` | CC BY 2.0 | Warren Noronha | [File:Bebinca com gelado.jpg](https://commons.wikimedia.org/wiki/File:Bebinca_com_gelado.jpg) |
| `cur_wi_bv_01` | Solkadhi | `/images/recipes/cur_wi_bv_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Kashmira3091 | [File:Solkadhi.jpg](https://commons.wikimedia.org/wiki/File:Solkadhi.jpg) |
| `cur_wi_bv_02` | Piyush | `/images/recipes/cur_wi_bv_02.webp` | `wikimedia_commons` | CC BY 2.0 | Swami Stream | [File:Fatfreelassi.jpg](https://commons.wikimedia.org/wiki/File:Fatfreelassi.jpg) |
| `cur_wi_bv_03` | Kokum Sharbat | `/images/recipes/cur_wi_bv_03.webp` | `wikimedia_commons` | CC BY 1.0 | Subray Hegde | [File:Garcinia indica red and yellow kokum drinks prepared from syrups.jpg](https://commons.wikimedia.org/wiki/File:Garcinia_indica_red_and_yellow_kokum_drinks_prepared_from_syrups.jpg) |
| `cur_wi_pk_01` | Chunda Sweet Mango Pickle | `/images/recipes/cur_wi_pk_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Muddu 2 | [File:Mango Murabba Homemade.jpg](https://commons.wikimedia.org/wiki/File:Mango_Murabba_Homemade.jpg) |
| `cur_wi_pk_03` | Ker Sangri Achar | `/images/recipes/cur_wi_pk_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | AKSHRAJJODHA | [File:Ker Sangri.jpg](https://commons.wikimedia.org/wiki/File:Ker_Sangri.jpg) |
| `cur_wi_ch_01` | Dry Garlic Peanut Chutney | `/images/recipes/cur_wi_ch_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rakesh Origanti | [File:Plain Dosa with Peanut Chutney.jpg](https://commons.wikimedia.org/wiki/File:Plain_Dosa_with_Peanut_Chutney.jpg) |
| `cur_wi_ch_03` | Kachri Chutney | `/images/recipes/cur_wi_ch_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Master Sahil Gaikwad | [File:The delicious Rajasthani food.png](https://commons.wikimedia.org/wiki/File:The_delicious_Rajasthani_food.png) |
| `cur_wi_fs_01` | Puran Poli | `/images/recipes/cur_wi_fs_01.webp` | `wikimedia_commons` | CC BY-SA 4.0 | PJeganathan | [File:Bobbattu (Puran Poli) in making in Kadapa, Andhra Pradesh.jpg](https://commons.wikimedia.org/wiki/File:Bobbattu_(Puran_Poli)_in_making_in_Kadapa,_Andhra_Pradesh.jpg) |
| `cur_wi_fs_02` | Ukadiche Modak | `/images/recipes/cur_wi_fs_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | imutkarshpatil | [File:Ukadiche Modak (Rice).jpg](https://commons.wikimedia.org/wiki/File:Ukadiche_Modak_(Rice).jpg) |
| `cur_wi_fs_03` | Churma Ladoo | `/images/recipes/cur_wi_fs_03.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Plantoholic | [File:Rajasthani Dal Bati Churma - Gurugram - Haryana - 03.jpg](https://commons.wikimedia.org/wiki/File:Rajasthani_Dal_Bati_Churma_-_Gurugram_-_Haryana_-_03.jpg) |
| `cur_wi_pk_02` | Gor Keri | `/images/recipes/cur_wi_pk_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Billjones94 | [File:Sweet and spicy mango pickle.jpg](https://commons.wikimedia.org/wiki/File:Sweet_and_spicy_mango_pickle.jpg) |
| `cur_wi_ch_02` | Thecha | `/images/recipes/cur_wi_ch_02.webp` | `wikimedia_commons` | CC BY-SA 4.0 | Rainmaker87 | [File:Vada Pav with Fresh green coriander and mint Chutney and Garlic chutney.jpg](https://commons.wikimedia.org/wiki/File:Vada_Pav_with_Fresh_green_coriander_and_mint_Chutney_and_Garlic_chutney.jpg) |
