-- Compare all four tile rows and both anchors without writing any display data.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_TEST")).."/willow-boss.lua")(root,hook,read,word,frame,entry,true)
    local log=assert(io.open(root.."panels.tsv","w"))
    local n=0
    local function record(pc)
        local before=pc==0xC2CC78
        if before then n=n+1 end
        log:write(string.format("%d %06X %04X %04X %04X %d\n",frame(),pc,word(0x9aa),word(0x980),word(0x1920),emu.getState().masterClock))
        log:flush()
        local file=assert(io.open(root.."panel-"..n..(before and "-in" or "-out")..".bin","wb"))
        local data={}
        for i=1,2048 do data[i]=string.char(read(0x81ff+i)) end
        file:write(table.concat(data))
        file:close()
    end
    hook(0xC2CC78,record)
    hook(0xC2CCA4,record)
    return original
end
