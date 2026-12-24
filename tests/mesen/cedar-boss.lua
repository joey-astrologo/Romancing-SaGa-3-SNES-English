-- Add read-only draw records to the existing assisted victory routes.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_VICTORY")))(root,hook,read,word,frame,entry)
    local targets=assert(io.open(root.."targets.tsv","w"))
    local speech=assert(io.open(root.."announcements.tsv","w"))
    local targetAt,speechAt
    local draws=0
    local function shot(name)
        local file=assert(io.open(root..name..".png","wb"))
        file:write(emu.takeScreenshot())
        file:close()
    end
    local function dump(name,start,size)
        local file=assert(io.open(root..name..".bin","wb"))
        local bytes={}
        for i=1,size do bytes[i]=string.char(read(start+i-1)) end
        file:write(table.concat(bytes))
        file:close()
    end
    local function record(pc)
        local call=pc==0xC244DB or pc==0xC244DF
        local log=call and targets or speech
        log:write(string.format("%d %06X %04X %04X %04X\n",frame(),pc,word(0x9AA),word(0x97E),word(0x980)))
        log:flush()
        if call then
            if pc==0xC244DB then draws=draws+1 end
            dump(draws..(pc==0xC244DB and "-input" or "-output"),0x8400,1024)
            if pc==0xC244DF and not targetAt then targetAt=frame()+12 end
        elseif word(0x9AA)==0x28CE and not speechAt then
            dump(pc==0xC2CC1A and "speech-input" or "speech-output",0x9C00,1024)
            if pc==0xC2CC1E then speechAt=frame()+16 end
        end
    end
    for _,pc in ipairs({0xC244DB,0xC244DF,0xC2CC1A,0xC2CC1E}) do hook(pc,record) end
    return function(now)
        original(now)
        if now==targetAt then shot("target") end
        if now==speechAt then shot("speech") end
    end
end
