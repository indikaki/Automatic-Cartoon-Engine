"""Original fictional stories inspired by everyday life."""
import json
from pathlib import Path
PLOTS = json.loads("[[\"නැතිවූ පසුම්බිය\",\"city\",\"අන්න පසුම්බියක් බිම තියෙනවා.\",\"අයිතිකාරයා නැතුව කලබල වෙලා ඇති.\",\"අපි බස් නැවතුමේ නිලධාරියා හමුවෙමු.\",\"කෙනෙක් පසුම්බියක් හොයනවා කියලා ආරංචියි.\",\"අයිතිකාරයා විස්තර හරියට කිව්වා.\",\"අපි පසුම්බිය නිලධාරියාට භාර දෙමු.\",\"අවංකකම නිසා අද කෙනෙකුට උදව් වුණා.\"],[\"පාසල් ගමන\",\"village\",\"අද පාසලට අලුත් පොත් ගෙනියන්න ඕනෑ.\",\"අපේ යාළුවාගේ පොත් බෑගය කැඩිලා.\",\"අපි පොත් ටික බෙදාගෙන ගෙනියමු.\",\"වැස්ස එන්න වගේ. සෙවණක් හොයමු.\",\"වැස්ස නැවතුණා. දැන් පාර ආරක්ෂිතයි.\",\"ගුරුතුමියට සිද්ධිය කියමු.\",\"එකට වැඩ කළාම ගමන පහසුයි.\"],[\"අම්මාට උදව්වක්\",\"village\",\"අම්මාට අද වැඩ ගොඩක් තියෙනවා.\",\"එළවළු ගන්නත් ඕනෑ නේද?\",\"අපි ලැයිස්තුවක් හදාගෙන යමු.\",\"මේ කඩේ අවශ්‍ය දේ නැහැ.\",\"අනිත් කඩේ එළවළු තියෙනවා.\",\"ඉතුරු සල්ලිත් අම්මාට දෙමු.\",\"පුංචි උදව්වක් වුණත් වටිනවා.\"],[\"අසල්වැසියාගේ වත්ත\",\"park\",\"අර සීයාගේ වත්තේ කොළ ගොඩක් වැටිලා.\",\"සීයාට තනියම අස් කරන්න අමාරුයි.\",\"අපි අවසර අරගෙන උදව් කරමු.\",\"කොළ ටික එක තැනකට එකතු කරමු.\",\"දැන් වත්තේ පාර පැහැදිලියි.\",\"සීයාට විවේක ගන්න පුළුවන්.\",\"අසල්වැසියන්ට උදව් කිරීම හොඳ දෙයක්.\"],[\"නැතිවූ යාළුවා\",\"park\",\"අපේ යාළුවා පේන්න නැහැ.\",\"අපි තනියම ඈතට යන්න හොඳ නැහැ.\",\"උද්‍යානයේ නිලධාරියාට කියමු.\",\"එයා පිවිසුම ළඟ ඉන්නවා කියලා කිව්වා.\",\"අපි නිලධාරියා එක්ක එතැනට යමු.\",\"අන්න අපේ යාළුවා ආරක්ෂිතව ඉන්නවා.\",\"ආයෙත් එකිනෙකාගෙන් ඈත් නොවී ඉමු.\"]]")

def build_real(index):
    title, place, *lines = PLOTS[index-1]
    names = ["කවිඳු", "මිනූ"]
    scenes = []
    def add(background, text, walk=False, speaker=0, shot="wide", seconds=10):
        actors = [dict(type="human", speaker=n, x=(170+k*220 if walk else 430+k*350), y=610, scale=1.15 if k==0 else 1.0, face=1 if walk or k==0 else -1, action="walk" if walk else "idle", dx=720 if walk else 0) for k,n in enumerate(names)]
        scenes.append(dict(background=background, visual=text or "දෙදෙනා මඟ දිගේ ඇවිද යති.", duration=seconds, lead=0.5, actors=actors, dialogue=[dict(speaker=names[speaker],text=text)] if text else [], directed=True, shot=shot))
    for i,line in enumerate(lines):
        add(place,line,speaker=i%2,shot="pair",seconds=12)
        add(place,"",walk=True,seconds=12)
        add(place,["අපි හොඳට හිතලා වැඩ කරමු.","හරි, අපි එකට ඉමු.","අපි පරිස්සමින් ඉදිරියට යමු."][i%3],speaker=1-i%2,shot="pair",seconds=9)
        add(place,"",walk=True,seconds=10)
    add("park","අද දවස අපිට හොඳ පාඩමක් ඉගැන්නුවා.",seconds=10)
    add("park","",walk=True,seconds=12)
    return dict(title=title,characters=dict.fromkeys(names,"human"),scenes=scenes)
