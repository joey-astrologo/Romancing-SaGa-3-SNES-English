-- Add a read-only victory observer to the compatibility opening.
return function(root,hook,r,w,frame)
    dofile(assert(os.getenv("RS_COMPAT_OBSERVER")))(root,hook,r,w,frame)
    local log=assert(io.open(root.."growth.tsv","w"))
    local function save(name,bytes)
        local f=assert(io.open(root..name,"wb"))
        f:write(bytes)
        f:close()
    end
    local function dump(name,addr,n,mem)
        local bytes={}
        for i=1,n do bytes[i]=string.char(emu.read(addr+i-1,mem or emu.memType.snesWorkRam)) end
        save(name..".bin",table.concat(bytes))
    end
    local function record(pc)
        local actor=w(0x9b8)
        log:write(string.format("%d %06X %04X %02X%04X %04X %04X %04X %02X %04X %02X %02X %02X %04X %d %d\n",
            frame(),pc,actor,r(0x9ac),w(0x9aa),w(0x97a),w(0x97e),w(0x980),r(0x93d),
            w(0x914),r(0x9bf),r(0x148a),r(actor+0x26),w(actor+0x34),w(0x2014),w(0x2094)))
        log:flush()
    end
    for _,pc in ipairs({0xc2cc78,0xc2db7c,0xc2dbe6,0xc2dd82,0xc2dd92,0xc2dc7c,
                         0xc2dcc7,0xc2dd25,0xc2cdf7,0xc2ce26,0xc2ce3b,0xc2ce3f,
                         0xc2cd9e,0xc2cda2,0xc2cdde,0xc2cde2,0xc2cee6,0xc2cf4b,0xc2e09c}) do
        hook(pc,record)
    end
    hook(0xc2db7c,function()
        dump("party",0x2280,5*128)
        dump("players",0xf000,0x46a)
        dump("positions",0x164b,54)
    end)
    hook(0xc2dbe6,function()
        dump(string.format("rates-%04X",w(0x9b8)),0x1489,17)
    end)
    hook(0xc2ce3b,function()
        dump(frame().."-pre",0x8000,0x4000)
    end)
    local shot
    hook(0xc2ce3f,function()
        shot=frame()+7
        dump(shot.."-gain",0x8000,0x4000)
    end)
    hook(0xc2e09c,function() dump("awards",0x2280,5*128) end)
    emu.addEventCallback(function()
        local t=frame()+1
        if shot and t<=shot then
            local png=emu.takeScreenshot()
            if t==shot then
                save(t..".png",png)
                dump(t.."-vram",0,65536,emu.memType.snesVideoRam)
                dump(t.."-oam",0,544,emu.memType.snesSpriteRam)
            end
        end
        if t==12581 or t==12700 or t==14000 then
            dump(t.."-field",0xf000,0x46a)
            dump(t.."-flags",0xf46a,0x100)
        end
    end,emu.eventType.endFrame)
end
