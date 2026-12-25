-- Controller only. A matched opening or a checkpoint before Sarah's turn.
local dir=assert(os.getenv("RS_OUT")).."/"
local id=assert(dir:match("/([a-z]+)/$"))
local cold=id=="party"
local t=cold and 0 or 10400
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function dump(a,n,space)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(a+i-1,space or ram)) end
    return table.concat(s)
end
local function save(name,data)
    local f=assert(io.open(dir..name,"wb"));f:write(data);f:close()
end
local function file(name)return assert(io.open(dir..name,"wb"))end
local log,frame,video,ppu,lights=file("draw.tsv"),file("state.bin"),file("video.bin"),file("layer.tsv"),file("light.tsv")
local cases={defend="la",flee="ra",bow="rblb",spear="Xlbrb",balm="XXrblb",punch="XXXlbrb",squall="Ylbrb",second="XDlbrb",
    skills="DlbrbDlbrbDlbrb",party="lbaarbaalbaarbaalbra"}
local schedule=assert(cases[id])
if id=="skills" then t=11980 end
local start=cold and 10200 or id=="skills" and 12000 or 10560
local finish=({defend=13200,flee=11000,party=12300})[id] or start+#schedule*60
if cold then
    dofile(assert(os.getenv("RS_OPENING")))
    hook(0xff07,function()if t==11980 then save("skills.mss",emu.createSavestate())end end)
else
    hook(0xff00,function()
        local f=assert(io.open(dir..(id=="skills"and "../party/skills.mss"or "../start.mss"),"rb"));emu.loadSavestate(f:read("*all"));f:close()
    end)
end
local monitor=-1
local serial=0
local shots={}
local special={[0xc23c48]=true,[0xc23c79]=true,[0xc23d1a]=true,[0xc23cd9]=true}
for _,pc in ipairs({0xc23c48,0xc23c4c,0xc23c79,0xc23c7d,0xc23cd9,0xc23cdd,0xc23d1a,0xc23d1e,
                    0xc2380f,0xc23817,0xc244db,0xc2cc1a,0xc2cc78,0xc2e09c})do
    hook(pc,function()
        local s=emu.getState()
        log:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X %02X %04X %04X %04X %04X %d %d\n",
            t,pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),r(0x92a),r(0x94b),
            s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock,s["ppu.scanline"]))
        log:flush()
        if id=="defend" and pc==0xc2cc78 then shots[t+20]=90+({[0x3792]=1,[0x3864]=2,[0x2cde]=3})[w(0x9aa)] end
        if special[pc]then
            serial=serial+1
            monitor=t+16
            shots[t+34]=serial
        end
        if pc>=0xc23c48 and pc<=0xc23d1e then
            save(string.format("%02d-%06X.bin",serial,pc),dump(0x8000,0x3000))
        end
    end)
end
for _,a in ipairs({0x2100,0x802100}) do
    emu.addMemoryCallback(function(a,v)
        if monitor<t then return end
        local s=emu.getState()
        lights:write(string.format("%d %06X %02X %d %d %d\n",t,a,v,s["ppu.scanline"],
                     s["memoryManager.hClock"],s["ppu.forcedBlank"]and 1 or 0))
    end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    if t<start and cold then return end
    if id=="skills" and t<start then emu.setInput({a=false},0);return end
    local pad={a=false,b=false,left=false,right=false,up=false,down=false,l=false,r=false}
    if t<start or (id=="defend" and t>=10680) then
        pad.a=t%30<4
    elseif (t-start)%60<4 then
        local i=(t-start)//60+1
        local key=schedule:sub(i,i)
        if key~=""then pad[({X="right",Y="left",D="down"})[key]or key]=true end
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t>(cold and 10100 or 10400)then
        frame:write(dump(0x2000,1280),dump(0xf000,1024),dump(0x914,2),dump(0xd018,2))
    end
    if t<=monitor then
        local s=emu.getState()
        ppu:write(string.format("%d %d %d %d %d %d %d %d %d\n",t,s["ppu.bgMode"],s["ppu.mainScreenLayers"],
            s["ppu.subScreenLayers"],s["ppu.forcedBlank"] and 1 or 0,s["ppu.layers[2].chrAddress"],
            s["ppu.layers[2].tilemapAddress"],s["ppu.layers[2].hscroll"],s["ppu.layers[2].vscroll"]))
        video:write(dump(0x3000,0x5000,emu.memType.snesVideoRam),dump(0,544,emu.memType.snesSpriteRam),
                    dump(0,512,emu.memType.snesCgRam))
    end
    if shots[t] then save(string.format("%02d.png",shots[t]),emu.takeScreenshot())end
    if t==finish then
        save("end.png",emu.takeScreenshot())
        for _,f in ipairs({log,frame,video,ppu,lights})do f:close()end
        emu.stop(0)
    end
end,emu.eventType.endFrame)
