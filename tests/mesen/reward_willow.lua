-- Read-only hooks for the WP bubble, ordinary item award and monetary reward.
return function(root,hook,read,word,frame,entry)
    local log=assert(io.open(root.."rewards.tsv","w"))
    local shots={}
    local function dump(name,addr,size)
        local bytes={}
        for i=1,size do bytes[i]=string.char(read(addr+i-1)) end
        local f=assert(io.open(root..name..".bin","wb"))
        f:write(table.concat(bytes))
        f:close()
    end
    local function draw(pc)
        local gain=pc==0xC2CDDE or pc==0xC2CDE2
        local coin=pc==0xC2CF4B or pc==0xC2CF4F
        local before=pc==0xC2CDDE or pc==0xC2CEE6 or pc==0xC2CF4B
        local name=gain and "gain" or "reward"
        local extra=gain and read(0x93d) or coin and read(0x91a) or read(0x946)
        log:write(string.format("%d %06X %02X%04X %04X %04X %02X\n",
            frame(),pc,read(0x9ac),word(0x9aa),word(0x97e),word(0x980),extra))
        log:flush()
        dump(name..(before and "-before" or "-after"),gain and 0x9c00 or 0x8a00,(gain or coin) and 1024 or 2048)
        if coin and before then dump("digits",0x9d7,read(0x91a)) end
        if not before then
            local cue=frame()+(gain and 6 or 12)
            for t=frame()+1,cue-1 do shots[t]="warm" end
            shots[cue]=name
        end
    end
    for _,pc in ipairs({0xC2CDDE,0xC2CDE2,0xC2CEE6,0xC2CEEA,0xC2CF4B,0xC2CF4F}) do
        hook(pc,draw)
    end
    return function(now)
        if shots[now]=="warm" then
            emu.takeScreenshot()
        elseif shots[now] then
            local f=assert(io.open(root..shots[now]..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
        end
    end
end
