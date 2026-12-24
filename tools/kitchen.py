"""Two pauses for Sarah and Thomas's moving request in the Sinon tavern."""
from dataclasses import dataclass
import json

from . import arrival, cartridge, exchange, latin, lettering, opening_english, opening_fit, relocation, sinon
from .remaster import check

COMMA, TURNS = 0x3C19F9, 0x3C19FB
QUESTION, FIRST, SECOND = 0x3C1A13, 0x3C1A1E, 0x3C1A30
MOVING, WALK, WAIT = 0x3C1A44, 0x3C1A53, 0x3C1A63


def english(db):
    source = {line:json.loads(cells) for line,cells in db.execute(
        "SELECT line,en_cells FROM messages WHERE line IN (59793,59803,59818)")}
    # Reviewed SFC edits keep each word in the original nine-column windows.
    check(source=={
        59793:["*NPCname $02",",","*newline",""],
        59803:["why don't you come with me?","*pause","*newline",
               "I could use your help rustling up something to eat.","*pause","",""],
        59818:["Pardon us, sir.","*newline","Permit us run of your kitchen!"]
    },"Review the kitchen adaptation against Steam")
    check(db.execute("SELECT archive_en FROM slots WHERE category='characters' AND slot=2").fetchone()
          ==("Sarah",),"Review Sarah's name")
    return ("won't you come with me?", "I could use your help", "making us a meal.",
            "Sir, may we use", "your kitchen, please?")


@dataclass(frozen=True)
class Kitchen(exchange.Exchange):
    words: tuple
    runs: tuple

    def at(self,pc):
        """Map a stock command after Thomas's answer to the relocated event."""
        pos = pc+self.end_delta
        for start,end,tokens in self.runs:
            check(not start<pc<end, "Inside replaced kitchen text")
            if pc>=end:
                pos += len(b"".join(tokens))-(end-start)
        return pos

    @property
    def tail_delta(self):
        return self.at(WAIT)-WAIT

    @property
    def kitchen_resumes(self):
        return (*self.resumes,self.at(COMMA))

    def translate_steps(self,steps):
        for step in super().translate_steps(steps):
            if not step.startswith("FC"):
                yield step
                continue
            pc = int(step[:6],16)-relocation.BUS-self.end_delta
            if pc<COMMA:
                yield step
                continue
            for start,end,tokens in self.runs:
                if start<=pc<end:
                    if pc==start:
                        yield from arrival.dispatches(self.at(start),tokens)
                    break
            else:
                yield f"{self.at(pc)+relocation.BUS:06X}"+step[6:]

    @property
    def kitchen_indices(self):
        return bytes(c-128 for start,_,tokens in self.runs if start<=MOVING
                     for token in tokens if token[0]>=0x50 for c in token[1:])

    def verify_kitchen(self,folder,shots,rom,custom):
        from .combined import LetteredPage
        question,help_line,meal,sir,request = self.words
        name = opening_fit.ink(opening_fit.SLOT,rom,"") if custom else latin.compose("Sarah",lettering.EXCHANGE)[0]
        # The game reserves one extra block after eight native characters.
        name_tiles = [*range(7),8] if custom else [0,1,2]
        first = name_tiles[-1]+1
        name.update((x+(112 if custom else 32),y) for x,y in latin.compose(",",lettering.EXCHANGE)[0])
        for key,lines,indices in (
            ("1A1E",(opening_fit.SLOT,question),(name_tiles,range(first,first+9))),
            ("1A30",(question,help_line,meal),(range(first,first+9),range(first+9,first+16),range(first+16,first+22))),
            ("1A63",(sir,request),(range(6),range(6,13)))):
            data = (folder/(key+".bin")).read_bytes()
            page = LetteredPage(lines,(),glyphs=lettering.EXCHANGE)
            tick = opening_english.verify_tiles(data,page,tuple(map(len,indices)),tile_ids=indices,name_ink=name)
            check(tick==shots[key], "Stale kitchen tiles")
        check((folder/"sarah.bin").read_bytes()==(b"" if custom else bytes(range(128))),"Wrong Sarah mask")
        stack = [row.split()[1:5] for row in (folder/"stack.tsv").read_text().splitlines()]
        back = f"{self.at(COMMA)+relocation.BUS:06X}"
        check([row for row in stack if row[1]==back]==[
            ["1",back,f"{sinon.END+self.tail_delta & 65535:04X}","D575" if custom else "D56F"]],
            "Wrong Sarah return or length")

    def extra_indices(self,hero,keep):
        return super().extra_indices(hero,keep)+self.kitchen_indices


def compile_event(rom,scene,words,glyphs):
    check(scene.data[COMMA+scene.end_delta-arrival.TARGET:]==rom[COMMA:sinon.END],
          "Changed exchange tail")
    check(len(words)==5 and set("".join(words)) <= glyphs.keys(),"Kitchen alphabet")
    check(tuple(latin.compose(t,glyphs)[1] for t in words)==(131,111,92,83,112),"Kitchen widths")
    def blocks(text,n):
        return tuple(cartridge.encode_blocks(text,n,glyphs))
    br = b"\x24"
    # The nine-block question already wrapped. Spend the old newline frame
    # skipping a blank instead of scrolling away the question.
    wrapped = bytes.fromhex("4E 01 50")
    runs = ((COMMA,TURNS,(*blocks(",",1),br)),
            (QUESTION,FIRST,blocks(words[0],9)),
            (FIRST+1,SECOND,(wrapped,*blocks(words[1],7),br,*blocks(words[2],6))),
            (MOVING,WALK,(*blocks(words[3],6),br,*blocks(words[4],7))))
    data = scene.data
    for start,end,tokens in reversed(runs):
        base = scene.end_delta-arrival.TARGET
        data = data[:base+start]+b"".join(tokens)+data[base+end:]
    check(arrival.TARGET+len(data)<=exchange.MASKS and
          rom[arrival.TARGET:arrival.TARGET+len(data)]==b"\xff"*len(data),"Unsafe kitchen placement")
    return Kitchen(**{**vars(scene),"data":data},words=words,runs=runs)
