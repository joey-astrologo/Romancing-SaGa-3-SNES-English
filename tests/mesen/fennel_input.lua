-- Same English dialogue presses as the Katarina power-on movie.
local keys={}
for _,range in ipairs({{2609,2673},{5562,6424},{7360,7663}}) do
    for t=range[1],range[2]-1 do keys[t]=false end
end
for _,at in ipairs({2622,2637,2669,5573,5606,5628,5654,5687,6419,7379,7600,7647}) do
    for t=at,at+3 do keys[t]="a" end
end
return keys
