import json,sys,subprocess,concurrent.futures as cf,os
VO=("A young Indian woman in her mid twenties, a warm, playful beauty creator with a natural urban Indian English accent, talks to her phone camera in a quiet bedroom. "
"Conversational, bright, slightly cheeky, brisk but clear, close dry microphone, no music, no sound effects, no room echo. Leave a clear one-second pause between the numbered lines and do not read the numbers. She says exactly:\n"
"1. \"Twenty twenty-seven is the year we finally stop overcomplicating skincare.\"\n"
"2. \"So let me show you the four Olivia products you actually need to keep your routine simple.\"\n"
"3. \"So, let's go!\"\n4. \"But first, a hydration break.\"\n"
"5. \"I start with the Skin Purifying Face Wash. It cleans gently, without drying my skin out.\"\n"
"6. \"Then the Clear Boost Serum, to keep my skin calm.\"\n"
"7. \"Then the Pink Strobe Cream. It primes, moisturises, and gives me this glow.\"\n"
"8. \"And finally, Ultra Protect, SPF fifty, for daily sun protection.\"\n"
"9. \"Simple skincare that actually works. Visit Olivia at Vadodara twenty twenty-seven!\"")
MU=("An original 45-second instrumental for a playful beauty creator reel, commercial electro-funk pop at exactly 122 BPM. No lead vocals, no speech. "
"0-10 s: light and bouncy, finger snaps, muted funk guitar, soft synth bass, leaving space for a voiceover. 10-17 s: the groove opens up into a fun hook with punchy synth brass stabs, claps and a round slap bass. "
"17-41 s: back to a steady, supportive bouncy groove with tight drums, snaps and a small melodic pluck. 41-45 s: a confident final brass hit, then a clean short ending. {x}")
jobs={'vo1':VO,'vo2':VO+"\nHer voice is slightly lower and smoother, like a friend sharing a tip.",'mu1':MU.format(x='Glossy, sunny, cheeky mood.'),'mu2':MU.format(x='Warm vintage disco-funk colour with a modern low end.')}
def go(k):
    json.dump({"model":"seed-audio-1.5","output_format":"wav","content":[{"type":"text","text":jobs[k]}]},open(k+'.json','w'))
    subprocess.run(['curl','-s','-m','110','-X','POST','https://argolink.io/api/v3/contents/generations','-H','Authorization: Bearer '+os.environ.get('ARGOLINK_API_KEY','proxy-injected'),'-H','Content-Type: application/json','--data','@'+k+'.json','-o',k+'_r.json'])
    try: u=json.load(open(k+'_r.json'))['content']['audios'][0]['url']
    except Exception: return k,open(k+'_r.json').read()[:300]
    subprocess.run(['curl','-s','-o',k+'.wav',u]); return k,subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k+'.wav'],capture_output=True,text=True).stdout.strip()
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,sys.argv[1:] or jobs): print(*r)
