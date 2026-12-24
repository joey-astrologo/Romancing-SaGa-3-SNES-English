-- Read-only captures around the enemy turn's actor name at bottom left.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_TEST")).."/cedar-boss.lua")(root,hook,read,word,frame,entry)
    local file=assert(io.open(root.."enemy.tsv","w"))
    local count,shots=0,{}
    local function record(pc)
        local before=pc==0xC2C9E2
        if before then count=count+1 end
        local cmd=word(0x99e)
        file:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X\n",
                   frame(),pc,read(0x9ac),word(0x9aa),word(0x97e),word(0x980),cmd,read(cmd+8)))
        file:flush()
        local bytes={}
        for i=1,1024 do bytes[i]=string.char(read(0xabff+i)) end
        local target=assert(io.open(root.."enemy-"..count..(before and "-input" or "-output")..".bin","wb"))
        target:write(table.concat(bytes))
        target:close()
        if before then shots[frame()+18]=count end
    end
    hook(0xC2C9E2,record)
    hook(0xC2C9E6,record)
    return function(now)
        original(now)
        if shots[now] then
            local target=assert(io.open(root.."enemy-"..shots[now]..".png","wb"))
            target:write(emu.takeScreenshot())
            target:close()
        end
    end
end
