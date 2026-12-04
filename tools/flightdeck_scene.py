"""Flight Deck (v0.8.0): the captain's seat. Out the windows the view cycles on 150 s: cruise over sunset
clouds, night with stars and city lights, a dusk approach with the runway and sequenced lights. Original art."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import avi
out = sys.argv[1]
css = avi.cockpit_css() + (
    "@media (prefers-reduced-motion: no-preference){.v1{animation:v1 150s ease-in-out infinite}.v2{animation:v2 150s ease-in-out infinite}.v3{animation:v3 150s ease-in-out infinite}}"
    "@keyframes v1{0%,30%{opacity:1}34%,96%{opacity:0}100%{opacity:1}}"
    "@keyframes v2{0%,30%{opacity:0}34%,63%{opacity:1}67%,100%{opacity:0}}"
    "@keyframes v3{0%,63%{opacity:0}67%,96%{opacity:1}100%{opacity:0}}")
views = ('<g class="bank">'
         f'<g class="v1">{avi.view_sunset()}</g>'
         f'<g class="v2" opacity="0">{avi.view_night()}</g>'
         f'<g class="v3" opacity="0">{avi.view_approach()}</g></g>')
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="400" viewBox="0 0 1600 400" preserveAspectRatio="xMidYMax slice">'
       '<!-- Flight Deck: the captain\'s seat (original artwork, MIT; generic cockpit, no real aircraft) -->'
       f'<style>{css}</style>' + avi.cockpit(views=views) + '</svg>')
open(out, 'w').write(svg); print('ok')
