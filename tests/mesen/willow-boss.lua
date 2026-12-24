-- Supplement the existing boss tests with read-only turn and reward captures.
return function(root,hook,read,word,frame,entry,birch)
    local dir=assert(os.getenv("RS_TEST")).."/"
    local enemy=dofile(dir.."enemy-willow.lua")(root,hook,read,word,frame,entry)
    local reward=dofile(dir.."reward_willow.lua")(root,hook,read,word,frame,entry,birch)
    local log=assert(io.open(root.."actions.tsv","w"))
    local shots={}
    local n=0
    local function save(name,data)
        local file=assert(io.open(root.."action-"..name,"wb"))
        file:write(data)
        file:close()
    end
    local function sample(pc)
        local before=pc==0xC2CC78
        if before then
            n=n+1
            shots[frame()+18]=n
        end
        local cmd=word(0x99e)
        log:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X\n",
                   frame(),pc,read(0x9ac),word(0x9aa),word(0x97e),word(0x980),cmd,read(cmd+8)))
        log:flush()
        local bytes={}
        for i=1,1024 do bytes[i]=string.char(read(0x83ff+i)) end
        save(n..(before and "-input.bin" or "-output.bin"),table.concat(bytes))
    end
    hook(0xC2CC78,sample)
    hook(0xC2CC7C,sample)
    return function(now)
        enemy(now)
        reward(now)
        if shots[now] then save(shots[now]..".png",emu.takeScreenshot()) end
    end
end
