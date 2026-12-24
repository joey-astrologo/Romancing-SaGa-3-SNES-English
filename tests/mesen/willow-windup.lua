-- Observe Gwayne’s three turns at fixed frame numbers.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_TEST")).."/willow-boss.lua")(root,hook,read,word,frame,entry)
    return function(now)
        original(now)
        if (now>=8710 and now<=8730) or (now>=9456 and now<=9510) or (now>=9893 and now<=9914) then
            local f=assert(io.open(root..now..".bin","wb"))
            local block={}
            for i=0,65535 do block[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            f:write(table.concat(block))
            f:close()
        end
    end
end
