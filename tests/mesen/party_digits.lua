-- The test borrows the normal Katarina input route. The assisted variants
-- supply six names and boundary values before the game opens the field menu.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local mode=root:find("/wide/",1,true) and 1 or root:find("/legacy/",1,true) and 2 or 0
    local function put(pos,x) emu.write(pos,x%256,emu.memType.snesWorkRam) end
    local function save(tag,a,n,mem)
        local data={}
        for j=0,n-1 do data[j+1]=string.char(emu.read(a+j,mem)) end
        local f=assert(io.open(root..frame..tag,"wb"))
        f:write(table.concat(data)) f:close()
    end
    local function supply()
        assert(read(0xf000)==7 and read(0xf319)==1)
        local ids={7,0,1,2,4,6}
        local hp={999,100,99,10,9,1}
        local lp={10,9,2,11,1,0}
        for i=5,0,-1 do
            local base=0xf000+128*i
            for j=0,127 do put(base+j,read(0xf000+j)) end
            put(base,ids[i+1])
            for j=20,22,2 do put(base+j,hp[i+1]) put(base+j+1,hp[i+1]//256) end
            put(base+24,lp[i+1]) put(base+25,i==3 and 11 or 10)
        end
        put(0xf319,6)
        for i=0,7 do put(0xf300+i,mode==1 and 0xfc or 0x80) end
    end
    local restore=root:find("/restore/",1,true)
    if restore then
        local monitor=assert(io.open(root.."writes.tsv","w"))
        emu.addMemoryCallback(function(_,v)
            if frame>=9440 and frame<9760 then
                local s=emu.getState()
                monitor:write(string.format("%d %d %d %d %d\n",frame,s["ppu.scanline"],
                    s["memoryManager.hClock"],s["ppu.forcedBlank"] and 1 or 0,v))
            end
        end,emu.callbackType.write,0x002118,0x002119,emu.cpuType.snes,emu.memType.snesMemory)
    end
    local function sample()
        frame=tick()
        if frame==7800 and mode~=0 then supply() end
        if restore and frame==7801 then
            put(0xf32e,0xe8)
            put(0xf018,1)
        end
        if frame>=7800 then
            entry("party",string.format("%04X %04X %04X %04X %04X %02X %02X",
                word(0xf30b),word(0xf30d),word(0x914),word(0xd9aa),word(0xd9ac),read(0x3d41),read(0x6db)))
        end
        if frame==8100 or frame==8250 or frame==9600 or frame==10110 then
            save(".vram",0,65536,emu.memType.snesVideoRam)
            save(".party",0xf000,1280,emu.memType.snesWorkRam)
        end
        return frame
    end
    local script=os.getenv("RS_BUSINESS"):gsub("party_digits.lua$","item_help_use.lua")
    dofile(script)(root,hook,entry,read,word,fail,sample)
end
