# Narration for the quick tour: one line per scene, a young, clear male voice (Kokoro).
# Writes narration.wav (the voice alone over clean silence, 1 s longer than the scenes) and
# durations.json (seconds per scene, sized to the voice plus a breath).
import sys, json, numpy as np, wave, os
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
M = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'tts')
VOICE = sys.argv[2] if len(sys.argv) > 2 else 'am_puck'
SPEED = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
LINES = ['Welcome to Mo-ed Ready.', 'Ministry events take more than a calendar. Volunteers, meals, tasks and money end up scattered across texts and spreadsheets. Mo-ed Ready brings it all into one place.', "Home shows what's coming up, what needs attention, and this week's tasks.", 'Tap the plus to start a new event. A short walkthrough asks for the basics, then a few yes or no questions, so each event only shows what you need.', 'Every event gets its own workspace, with the heart of it right on top: the theme, the purpose, and the key verse.', 'Tasks run from prep to teardown. Assign them to anyone on your team, and say how many hands each one needs.', 'The Prayer area keeps your intercession list, declarations, and scripture together, and remembers what God did.', 'Your contacts live in one place, under People. Bring them in from a spreadsheet or your phone.', 'Then pull them into any event, without retyping a thing.', 'My Stuff, at the top of Home, shows everything on your plate, across every event. Your tasks, what you lead, and who to follow up with.', 'The day before, reminders are already written. Text or email each volunteer in one tap.', "When you're ready to invite people, every list has its own link and QR code.", 'Guests and volunteers sign up for a shift, or RSVP, right from their phone. No account needed.', "Then watch your volunteer goal fill up, and see exactly who's coming.", 'On event day, the schedule, check-in, and phone list are one tap away.', 'Volunteers and guests can even check themselves in, with a QR code at the door.', 'Afterward, the Event Recap puts attendance, decisions, money, and answered prayer on one page.', 'It works on a phone or a laptop, even without signal. Plan it once, and share it everywhere.']
# The engine misreads a few words, so each line is turned into sounds first and those words are corrected.
FIX = {'tˈɪɹdaʊn': 'tˈɛɹdaʊn', 'ɹᵻkˈæp': 'ɹˈiːkæp', 'mˈoʊˈɛd': 'moʊˈɛd'}
k = Kokoro(os.path.join(M, 'kokoro-v1.0.onnx'), os.path.join(M, 'voices-v1.0.bin'))
SR = 24000; LEAD = 0.38; TAIL = 0.42
clips, durs = [], []
for i, line in enumerate(LINES):
    ph = k.tokenizer.phonemize(line, 'en-us')
    for x, y in FIX.items(): ph = ph.replace(x, y)
    a, sr = k.create(ph, voice=VOICE, speed=SPEED, lang='en-us', is_phonemes=True); SR = sr
    a = np.asarray(a, dtype=np.float32)
    nz = np.where(np.abs(a) > 0.004)[0]
    if len(nz): a = a[max(0, nz[0] - 200): nz[-1] + 1200]
    f = min(240, len(a) // 4); a[:f] *= np.linspace(0, 1, f); a[-f * 4:] *= np.linspace(1, 0, f * 4)  # no click or hiss tail at the edges
    d = max(3.4 if i else 2.8, LEAD + len(a) / sr + TAIL)
    durs.append(round(d, 2)); clips.append(a)
total = sum(durs)
out = np.zeros(int(SR * (total + 1)), np.float32); t = 0.0
for a, d in zip(clips, durs):
    i = int((t + LEAD) * SR); out[i:i + len(a)] += a; t += d
out = out[:int(SR * total)]
out = out / max(1e-6, np.abs(out).max()) * 0.85
out = np.concatenate([out, np.zeros(SR, np.float32)])
w = wave.open(os.path.join(D, 'narration.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
json.dump(durs, open(os.path.join(D, 'durations.json'), 'w'))
print('voice', VOICE, 'total', round(total, 1), 's', durs)
