s=open('index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
r('A call that bottlenose dolphins at Dolphin Reef in Eilat made in four separate years. The whistle rises, dips and falls, and two noisy bursts land on top about a third of a second apart.','A call recorded again and again among the dolphins at Dolphin Reef in Eilat. What looks like one whistle rises, dips and falls, and two noisy bursts land on top about a third of a second apart.')
r('<h2>Ten calls, four years, nearly the same shape</h2><p>Pick one to hear it above. Height is pitch, from 0 to 30 kHz.</p>','<h2>Ten of the clearest calls</h2><p>Pick one to hear it above. Height is pitch, from 0 to 30 kHz. These were chosen for being clear, so they look more alike than a random ten would.</p>')
a=s.index('<h2>How often it turned up</h2>'); b=s.index('</section>',a)
s=s[:a]+'''<h2>How often it turned up</h2><div class="nums">
<div><b class="n">29 dates</b>at least, in 36 labelled recordings from one winter, 2019 to 2020</div>
<div><b class="n">100 of 128</b>whistles of this type had both bursts, when enough sound came before them to check. For other types it was 3 of 117</div>
<div><b class="n">327 ms</b>is the typical time between the starts of the two bursts. Half of the calls measured fall between 310 and 348 ms</div></div>
<p>A computer search of 114 more hours found 229 complete calls in 103 clips, where 10 to 23 would be expected by chance. They are dated 2019 (9), 2020 (51), 2021 (145) and 2023 (24). Calls come in runs, often about 1.4 seconds apart, so 229 is not 229 separate occasions. None turned up in 5.4 hours from 2024, and there is no audio from 2022.</p>
<p>The whistles that could be checked had longer recordings than most, so their share with both bursts is probably higher than for the type as a whole.</p>'''+s[b:]
a=s.index('<h2>What the checks showed</h2>'); b=s.index('</ul>',a)
s=s[:a]+'''<h2>What the checks showed</h2><ul>
<li>In the 123 loudest calls, the second burst didn't match the first, and no two calls had matching bursts. That argues against an echo or a replayed recording.</li>
<li>In a blind picture check, 54 of 60 calls picked at random were clear. So were 22 of 60 sounds the search had passed over, which means it misses real calls.</li>
<li>The whistle can be traced clearly through the second burst in 89 of 222 calls. One continuous whistle is the best reading, not a proven one.</li>
<li>All of the pictures were read by AI. A dolphin sound expert still needs to check them.</li>'''+s[b:]
r('The third-of-a-second peak stood out only after keeping bursts of 80 ms or longer, a choice made after seeing the first results.','The third-of-a-second peak stood out only after two choices made later: keeping bursts of 80 ms or longer, and ignoring gaps under 150 ms.')
r('It was not found in 24 hours of recordings of other dolphins at Oltremare, Italy.','It was not found in 24 hours of recordings of other dolphins at Oltremare, Italy. That search caught only 18% of the bursts people had labelled, so it could have missed rare calls.')
r('A 2005 study of other captive dolphins described','A 2005 study of captive dolphins in Sweden described')
r('<td>about 149 ms</td><td>about 193 ms</td>','<td>about 150 ms</td><td>about 193 ms</td>')
r('<td>only in play-fights</td>','<td>only in play-fights, as a whole signal</td>')
r('Only a summary of','Only the abstract of')
r('<li><strong>How many separate occasions there were.</strong> The recordings have no session names.</li>','<li><strong>How many occasions after March 2020.</strong> Those clips have a year but no date or session name.</li>')
r('The recordings have no video or notes on behaviour.','The released recordings come with no notes on behaviour.')
r('The next step is to ask the OpenWhistle team for video around these 229 calls.','The next step is to ask the OpenWhistle team whether they have already described this call, then whether video exists for some of these moments. Their paper says video is available at the site.')
r('made in','recorded in') if s.count('made in')==1 else None
open('index.html','w').write(s)
