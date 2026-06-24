fertilizer_dic = {
        'NHigh': """The N value of your soil is high and might give rise to weeds.
        <br/> Please consider the following suggestions:
        <br/><br/> 1. <i>Add sawdust or fine woodchips to your soil</i> – carbon in sawdust/woodchips absorbs excess nitrogen.

        <br/>2. <i>Plant heavy nitrogen feeding plants</i> – tomatoes, corn, broccoli, cabbage and spinach use up nitrogen quickly.

        <br/>3. <i>Water</i> – soaking soil can help leach nitrogen deeper, leaving less near the root zone.

        <br/>4. <i>Sugar</i> – limited studies show sugar may help reduce available nitrogen in soil.

        <br/>5. <i>Do nothing</i> – if plants are producing well, let them use the excess nitrogen before the next crop.""",

        'Nlow': """The N value of your soil is low.
        <br/> Please consider the following suggestions:

        <br/><br/> 1. <i>Manure</i> – adds nitrogen and organic matter to the soil.

        <br/> 2. <i>Coffee grinds</i> – nitrogen-rich green compost material.

        <br/>3. <i>Plant nitrogen fixing plants</i> – peas, beans and soybeans increase soil nitrogen.

        <br/>4. Plant green manure crops like cabbage, corn and broccoli.

        <br/>5. Add composted manure to the soil.

        <br/>6. Use NPK fertilizers with a high N value.""",

        'PHigh': """The P value of your soil is high.
        <br/> Please consider the following suggestions:

        <br/><br/>1. <i>Avoid adding manure</i> – manure contains many key nutrients for your soil but typically including high levels of phosphorous. Limiting the addition of manure will help reduce phosphorus being added.

        <br/>2. <i>Use only phosphorus-free fertilizer</i> – if you can limit the amount of phosphorous added to your soil, you can let the plants use the existing phosphorus while still providing other key nutrients such as Nitrogen and Potassium. Find a fertilizer with numbers such as 10-0-10, where the zero represents no phosphorous.

        <br/>3. <i>Water your soil</i> – soaking your soil liberally will aid in driving phosphorous out of the soil. This is recommended as a last ditch effort.

        <br/>4. Plant nitrogen fixing vegetables to increase nitrogen without increasing phosphorous (like beans and peas).

        <br/>5. Use crop rotations to decrease high phosphorous levels""",

        'Plow': """The P value of your soil is low.
        <br/> Please consider the following suggestions:

        <br/><br/>1. <i>Bone meal</i> – a fast acting source that is made from ground animal bones which is rich in phosphorous.

        <br/>2. <i>Rock phosphate</i> – a slower acting source where the soil needs to convert the rock phosphate into phosphorous that the plants can use.

        <br/>3. <i>Phosphorus Fertilizers</i> – applying a fertilizer with a high phosphorous content in the NPK ratio (example: 10-20-10, 20 being phosphorous percentage).

        <br/>4. <i>Organic compost</i> – adding quality organic compost to your soil will help increase phosphorous content.

        <br/>5. <i>Manure</i> – as with compost, manure can be an excellent source of phosphorous for your plants.

        <br/>6. <i>Clay soil</i> – introducing clay particles into your soil can help retain & fix phosphorus deficiencies.

        <br/>7. <i>Ensure proper soil pH</i> – having a pH in the 6.0 to 7.0 range has been scientifically proven to have the optimal phosphorus uptake in plants.

        <br/>8. If soil pH is low, add lime or potassium carbonate to the soil as fertilizers. Pure calcium carbonate is very effective in increasing the pH value of the soil.

        <br/>9. If pH is high, addition of appreciable amount of organic matter will help acidify the soil. Application of acidifying fertilizers, such as ammonium sulfate, can help lower soil pH""",

        'KHigh': """The K value of your soil is high.
        <br/> Please consider the following suggestions:

        <br/><br/>1. <i>Loosen the soil</i> deeply with a shovel, and water thoroughly to dissolve water-soluble potassium. Allow the soil to fully dry, and repeat digging and watering the soil two or three more times.

        <br/>2. <i>Sift through the soil</i>, and remove as many rocks as possible, using a soil sifter. Minerals occurring in rocks such as mica and feldspar slowly release potassium into the soil slowly through weathering.

        <br/>3. Stop applying potassium-rich commercial fertilizer. Apply only commercial fertilizer that has a '0' in the final number field. Commercial fertilizers use a three number system for measuring levels of nitrogen, phosphorous and potassium. The last number stands for potassium. Another option is to stop using commercial fertilizers all together and to begin using only organic matter to enrich the soil.

        <br/>4. Mix crushed eggshells, crushed seashells, wood ash or soft rock phosphate to the soil to add calcium. Mix in up to 10 percent of organic compost to help amend and balance the soil.

        <br/>5. Use NPK fertilizers with low K levels and organic fertilizers since they have low NPK values.

        <br/>6. Grow a cover crop of legumes that will fix nitrogen in the soil. This practice will meet the soil’s needs for nitrogen without increasing phosphorus or potassium.
        """,

        'Klow': """The K value of your soil is low.
        <br/>Please consider the following suggestions:

        <br/><br/>1. Mix in muricate of potash or sulphate of potash
        <br/>2. Try kelp meal or seaweed
        <br/>3. Try Sul-Po-Mag
        <br/>4. Bury banana peels an inch below the soils surface
        <br/>5. Use Potash fertilizers since they contain high values potassium
        """
    }


import csv
from pathlib import Path

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "Data-raw"
_fertilizer_data = None


def _load_fertilizer_data():
    global _fertilizer_data
    if _fertilizer_data is None:
        path = _DATA_DIR / "FertilizerData.csv"
        rows = {}
        with open(path, newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                crop = row["Crop"].strip().lower()
                rows[crop] = {
                    "N": float(row["N"]),
                    "P": float(row["P"]),
                    "K": float(row["K"]),
                }
        _fertilizer_data = rows
    return _fertilizer_data


def get_crop_list():
    return sorted(_load_fertilizer_data().keys())


def get_fertilizer_advice(crop, nitrogen, phosphorus, potassium):
    data = _load_fertilizer_data()
    crop_key = crop.strip().lower()
    ideal = data.get(crop_key)
    if ideal is None:
        return None, f"Crop '{crop}' not found in fertilizer dataset."

    advice = []
    for nutrient, value, col, high_key, low_key in [
        ("Nitrogen", nitrogen, "N", "NHigh", "Nlow"),
        ("Phosphorus", phosphorus, "P", "PHigh", "Plow"),
        ("Potassium", potassium, "K", "KHigh", "Klow"),
    ]:
        target = ideal[col]
        if value > target * 1.1:
            advice.append(f"<h4>{nutrient} is high (soil: {value}, ideal: {target})</h4>{fertilizer_dic[high_key]}")
        elif value < target * 0.9:
            advice.append(f"<h4>{nutrient} is low (soil: {value}, ideal: {target})</h4>{fertilizer_dic[low_key]}")
        else:
            advice.append(f"<h4>{nutrient} is balanced (soil: {value}, ideal: {target})</h4><p>No major adjustment needed.</p>")

    return advice, None