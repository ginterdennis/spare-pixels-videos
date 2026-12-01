# Rebuilds the brand's round icon and horizon arc (from the Sigmoid Horizon design system assets)
import math
stars = [(165,690,1.7,.51),(216,793,1.9,.53),(505,236,.7,.44),(585,69,1.9,.35),(233,42,2.2,.68),(875,616,.8,.41),(498,116,2.1,.44),(155,818,.9,.80),(453,552,1.2,.52),(187,37,2.0,.35),(780,209,2.2,.78),(755,763,1.6,.67),(122,476,1.9,.33),(923,888,1.3,.44),(451,386,2.2,.45),(27,93,1.8,.85),(496,492,1.5,.69),(222,609,1.5,.60),(181,170,1.2,.80),(347,597,1.2,.27),(66,814,1.9,.44),(683,676,2.0,.82),(407,989,2.1,.58),(883,491,1.3,.36),(876,162,.8,.72),(774,483,2.0,.23),(258,290,1.3,.31),(69,338,2.0,.84),(746,479,1.1,.82),(526,729,.7,.34),(838,795,2.0,.59),(426,581,2.0,.40),(534,276,1.9,.21),(685,954,.7,.59),(644,852,1.6,.37),(406,959,2.1,.29),(95,94,.7,.49),(141,867,1.7,.28),(539,324,1.4,.34),(166,184,1.3,.66),(550,46,1.8,.77),(774,791,.7,.50),(63,764,1.0,.66),(253,697,1.2,.23),(389,309,2.1,.39),(503,549,2.1,.26),(601,508,1.8,.83),(310,699,1.5,.56),(64,815,2.2,.43),(318,993,.9,.25),(73,814,1.8,.49),(621,20,1.7,.49),(517,389,1.3,.35),(49,434,1.1,.66),(817,724,1.4,.35)]
def sig(x): return 1/(1+math.exp(-x))
k=10.4
pts=[]
for i in range(221):
    u=i/220; x=190+625*u
    f=(sig(k*(u-.5))-sig(-k/2))/(sig(k/2)-sig(-k/2))
    y=549.3-(549.3-185.0)*f
    pts.append(f"{x:.1f} {y:.1f}")
path="M"+" L".join(pts)
ring='M265 615 A235 235 0 1 1 735 615 A235 235 0 1 1 265 615'
rim='M-400.0 1038.8 A1040 1040 0 0 1 1400.0 1038.8'
s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000"><defs>
<filter id="g0" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="9000" height="9000"><feGaussianBlur stdDeviation="28"/></filter>
<filter id="g1" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="9000" height="9000"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="rim" x1="-400" y1="0" x2="1400" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FF2FD0"/><stop offset="0.5" stop-color="#B05CFF"/><stop offset="1" stop-color="#22E6FF"/></linearGradient>
<linearGradient id="tr" x1="190" y1="0" x2="815" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#22E6FF" stop-opacity="0"/><stop offset="0.35" stop-color="#22E6FF"/><stop offset="1" stop-color="#E8FDFF"/></linearGradient>
<mask id="above" maskUnits="userSpaceOnUse" x="-5000" y="-5000" width="10000" height="10000"><rect x="-5000" y="-5000" width="10000" height="10000" fill="#fff"/><circle cx="500" cy="1560" r="1040" fill="#000"/></mask>
<clipPath id="c"><circle cx="500" cy="500" r="480"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="1000" height="1000" fill="#05030B"/>
{"".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x,y,r,o in stars)}
<g transform="translate(0 70)"><circle cx="500" cy="1560" r="1040" fill="#07040F"/>
<g mask="url(#above)"><circle cx="500" cy="615" r="235" fill="#FF2FD0" opacity=".16" filter="url(#g0)"/>
<path d="{ring}" fill="none" stroke="#FF5ADF" stroke-width="27.2" opacity=".45" filter="url(#g0)"/>
<path d="{ring}" fill="none" stroke="#FF5ADF" stroke-width="13.6" opacity=".85" filter="url(#g1)"/>
<path d="{ring}" fill="none" stroke="#FF5ADF" stroke-width="8"/>
<path d="{ring}" fill="none" stroke="#FFE3F8" stroke-width="3" opacity=".9"/></g>
<path d="{rim}" fill="none" stroke="url(#rim)" stroke-width="60" opacity=".45" filter="url(#g0)"/>
<path d="{rim}" fill="none" stroke="url(#rim)" stroke-width="16" opacity=".9" filter="url(#g1)"/>
<path d="{rim}" fill="none" stroke="url(#rim)" stroke-width="7"/>
<path d="{rim}" fill="none" stroke="#fff" stroke-width="2" opacity=".85"/>
<path d="{path}" fill="none" stroke="url(#tr)" stroke-width="21.7" stroke-linecap="round" opacity=".45" filter="url(#g1)"/>
<path d="{path}" fill="none" stroke="url(#tr)" stroke-width="7" stroke-linecap="round"/>
<circle cx="815" cy="185" r="26" fill="#22E6FF" opacity=".6" filter="url(#g1)"/><circle cx="815" cy="185" r="11" fill="#fff"/></g></g></svg>'''
open('public/icon.svg','w').write(s)
h='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 500" width="2000" height="500"><defs>
<filter id="g0" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="9000" height="9000"><feGaussianBlur stdDeviation="28"/></filter>
<filter id="g1" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="9000" height="9000"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="rim" x1="0" y1="0" x2="2000" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FF2FD0"/><stop offset="0.5" stop-color="#B05CFF"/><stop offset="1" stop-color="#22E6FF"/></linearGradient></defs>
<circle cx="1000" cy="2720" r="2600" fill="#07040F"/>
<path d="M0 320.0 A2600 2600 0 0 1 2000 320.0" fill="none" stroke="url(#rim)" stroke-width="60" opacity=".45" filter="url(#g0)"/>
<path d="M0 320.0 A2600 2600 0 0 1 2000 320.0" fill="none" stroke="url(#rim)" stroke-width="16" opacity=".9" filter="url(#g1)"/>
<path d="M0 320.0 A2600 2600 0 0 1 2000 320.0" fill="none" stroke="url(#rim)" stroke-width="7"/>
<path d="M0 320.0 A2600 2600 0 0 1 2000 320.0" fill="none" stroke="#fff" stroke-width="2" opacity=".85"/></svg>'''
open('public/horizon.svg','w').write(h)
print("ok")
