#!/bin/bash
# Di Nardo, de Marco, Scaradozzi 2025, CC BY 4.0, doi:10.17882/109081 (official SEANOE file URLs)
B=https://www.seanoe.org/data/00979/109081/data
cd /Users/matt/Worker/data/oltremare/raw
echo 122902.zip 122870.xlsx 122802.rar 122863.rar 122865.rar 122869.rar 122888.rar 122892.rar 122900.rar | tr ' ' '\n' | xargs -P 3 -I{} curl -sSfL -C - --retry 8 --retry-delay 10 -o {} $B/{}
echo done; ls -la
