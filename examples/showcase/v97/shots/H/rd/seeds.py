import json
# drop landings on the paper: (dx, dy, phase-2 frame) relative to the flame at the frame centre (540,675); sim = 1/4 scale, GL y up
D = [(-250,-240,0),(230,-290,0),(-300,60,1),(290,120,2),(-170,270,3),(180,300,3),(30,-340,4),(-60,350,5),(310,-100,6),(-320,-130,7)]
SIMW, SIMH = 270, 338
def sim(d): return [round((540+dx)/4,1), round(SIMH-1-(675+dy)/4,1), fr] if False else [round((540+d[0])/4,1), round(SIMH-1-(675+d[1])/4,1), d[2]]
SEEDS = [sim(d) for d in D]
def query(f=0.039, k=0.0585, spf=190, nf=30): return f"f={f}&k={k}&spf={spf}&nf={nf}&seeds=" + json.dumps(SEEDS, separators=(',', ':'))
if __name__ == "__main__": print(query())
