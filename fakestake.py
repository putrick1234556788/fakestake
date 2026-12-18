"""
FakeStake - kasino med lekepenger
Spill: Dice, Limbo, Mines, Crash, Plinko, Coinflip, Hi-Lo, Roulette, Slots, Chicken + Dashboard + delt toppliste + Texas Hold'em-turnering

Kjør:        python fakestake.py
Over nett:   python fakestake.py --lan      (andre på samme nettverk åpner lenken som vises)
Lag exe:     pip install pyinstaller
             pyinstaller --onefile --name FakeStake fakestake.py
Toppliste lagres i fakestake_toppliste.json ved siden av filen.
På en hosting-tjeneste (som setter miljøvariabelen PORT) starter den automatisk for alle.
Texas Hold'em: turnering for 2-5 spillere. Verten starter når minst 2 har blitt med.
"""
import argparse
import collections
import hmac
import http.server
import itertools
import random
from urllib.parse import urlparse, parse_qs
import json
import os
import re
import socket
import sys
import threading
import time
import webbrowser

HTML = r'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<title>Casino Von-Grovenfelt – kasino med lekepenger</title>
<meta name="claude:search" content="Et kasino i Stake-stil med kun lekepenger. Du spiller Dice, Limbo, Mines, Crash og Plinko mot en saldo på 1000 kr som lagres i nettleseren. Mørkt, moderne design med animasjoner, historikk over de siste resultatene og profitt for økten.">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
*{box-sizing:border-box;margin:0}
:root{--bg:#04060c;--p:rgba(10,14,28,.72);--p2:rgba(34,46,84,.7);--t:#dfe6ff;--m:#8393b8;--g:#3df5b0;--r:#ff4d6d;--b:rgba(130,150,255,.2);box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
html{scroll-padding-top:env(safe-area-inset-top,0px)}
body{background:var(--bg);color:var(--t);font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;min-height:100vh}
header{display:flex;align-items:center;gap:12px;padding:12px 18px;background:var(--p);border-bottom:1px solid var(--b)}
.logo{font-weight:800;letter-spacing:.1em;font-size:18px}.logo b{color:var(--g)}
.bal{margin-left:auto;background:var(--bg);border:1px solid var(--b);padding:8px 14px;border-radius:8px;font-weight:700;font-variant-numeric:tabular-nums}
button{font:inherit;cursor:pointer;border:0;border-radius:8px;color:inherit}
.ghost{background:var(--p2);padding:8px 12px}.ghost:hover{background:var(--b)}
nav{display:flex;gap:8px;padding:14px 18px;overflow-x:auto;max-width:1100px;margin:auto}
nav{scrollbar-width:none;-ms-overflow-style:none}nav::-webkit-scrollbar{display:none}
nav button{background:var(--p);border:1px solid var(--b);padding:10px 18px;white-space:nowrap;font-weight:700}
nav button.on{background:var(--g);color:#04210a;border-color:var(--g)}
main{display:grid;grid-template-columns:300px 1fr;gap:14px;padding:0 18px 18px;max-width:1100px;margin:auto}
@media(max-width:760px){main{grid-template-columns:1fr}.stage{order:-1}}
.panel,.stage{background:var(--p);border:1px solid var(--b);border-radius:14px;padding:16px}
.stage{min-height:480px;padding-top:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;position:relative}
label{display:block;color:var(--m);font-size:12px;font-weight:700;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.05em}
input[type=text]{width:100%;background:var(--bg);border:1px solid var(--b);color:var(--t);padding:11px;border-radius:8px;font:inherit}
input:focus{outline:2px solid var(--g);outline-offset:-1px}
input[type=range]{width:100%;accent-color:var(--g)}
.row{display:flex;gap:6px}.row>*{flex:1}
.go{width:100%;margin-top:18px;padding:15px;background:var(--g);color:#04210a;font-weight:800;font-size:16px;box-shadow:0 4px 0 #17a06b;transition:transform .08s}
.go:active{transform:translateY(3px);box-shadow:0 1px 0 #17a06b}.go:disabled{opacity:.5}
.seg button{background:var(--bg);padding:9px;border:1px solid var(--b);font-weight:600}.seg .on{background:var(--p2);border-color:var(--g)}
#msg{margin-top:12px;min-height:22px;font-weight:800}
.w{color:var(--g)}.l{color:var(--r)}
.big{font-size:clamp(44px,12vw,84px);font-weight:800;font-variant-numeric:tabular-nums;transition:color .2s}
#hist{display:flex;gap:6px;position:absolute;top:12px;left:12px;right:12px;justify-content:flex-end;overflow:hidden}
.chip{padding:4px 10px;border-radius:99px;font-size:12px;font-weight:800;background:var(--p2);animation:pop .25s}
@keyframes pop{from{transform:scale(.5);opacity:0}}
canvas{width:100%;max-width:640px;border-radius:10px;background:var(--bg)}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;width:100%;max-width:420px}
.tile{aspect-ratio:1;background:var(--p2);border-radius:10px;font-size:30px;border-bottom:4px solid var(--b);transition:transform .1s,background .15s}
.tile:hover:not(:disabled){transform:translateY(-3px);background:var(--b)}
.tile.s{background:#0c3a1f;border-color:var(--g);animation:pop .25s}.tile.x{background:#4a1822;border-color:var(--r);animation:pop .25s}
.bar{position:relative;width:100%;max-width:460px;height:14px;border-radius:9px;background:var(--r);margin:30px 0}
.bar i{position:absolute;top:0;bottom:0;background:var(--g);border-radius:9px}
.bar u{position:absolute;top:-12px;width:4px;height:38px;background:var(--t);border-radius:3px;left:0;transition:left .45s cubic-bezier(.2,.9,.3,1)}
.stats{color:var(--m);font-size:13px;margin-top:8px}
body{background:#04060c}
#globe{position:fixed;inset:0;width:100%;height:100%;max-width:none;border-radius:0;background:none;z-index:0;pointer-events:none}
header,nav,main{position:relative;z-index:1}
header,.panel,.stage{backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.panel,.stage{border-color:rgba(130,150,255,.18);box-shadow:0 0 70px rgba(60,90,255,.1)}
canvas{background:rgba(4,6,12,.5)}
.logo b{text-shadow:0 0 14px var(--g)}
.live{position:fixed;left:18px;bottom:12px;z-index:2;font:600 12px ui-monospace,Consolas,monospace;color:#8fffd6;text-shadow:0 0 10px #3df5b0}
.wrap{flex-wrap:wrap}.wrap button{flex:1 1 44%}
.coin{width:150px;height:150px;border-radius:50%;display:grid;place-items:center;font-size:64px;font-weight:800;background:radial-gradient(circle at 30% 30%,#ffe9a3,#e0a82e);color:#6b4a00;border:6px solid #b8851a;box-shadow:0 0 50px rgba(255,200,60,.35)}
.card{width:120px;height:170px;background:#f4f6fb;color:#111;border-radius:14px;display:grid;place-items:center;font-size:44px;font-weight:800;box-shadow:0 0 40px rgba(120,150,255,.35)}.card.r{color:#d11a3a}
.reels{display:flex;gap:12px}.reel{width:100px;height:120px;display:grid;place-items:center;font-size:56px;background:var(--bg);border:1px solid var(--b);border-radius:14px;box-shadow:inset 0 0 20px rgba(0,0,0,.7)}
main.v #pg{display:none}@media(max-width:760px){main.v .stage{order:0}}
main.home{grid-template-columns:1fr}main.home .panel{display:none}
.sb{padding:11px;font-weight:700;text-align:left}.sb.on{background:var(--g);color:#04210a}
.logo{cursor:pointer}.kr.me{color:var(--g);font-weight:700}
.hm{width:100%;display:flex;flex-direction:column;gap:18px}
.hero{text-align:center;padding:22px 10px 4px}.hero h1{font-size:clamp(40px,9vw,76px);letter-spacing:.1em;font-weight:900}.hero h1 b{color:var(--g);text-shadow:0 0 26px var(--g)}
.hero p{color:var(--m)}.hl{color:var(--m);font-size:13px;margin-bottom:6px}
.hk{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:16px}
.hk>div{background:rgba(20,28,56,.5);border:1px solid var(--b);border-radius:12px;padding:10px 18px;min-width:150px}.hk small{display:block;color:var(--m);font-size:11px;letter-spacing:.06em}.hk b{font-size:20px}
.hk>button{padding:10px 20px;font-weight:700}
.hm h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--m)}
.gg{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}
.gc{display:flex;flex-direction:column;align-items:flex-start;gap:4px;padding:16px;text-align:left;background:rgba(20,28,56,.55);border:1px solid var(--b);transition:transform .15s,border-color .15s,box-shadow .15s}
.gc:hover{transform:translateY(-4px);border-color:var(--g);box-shadow:0 8px 30px rgba(61,245,176,.15)}.gc span{font-size:34px}.gc b{font-size:16px}.gc small{color:var(--m);font-size:12px}
.stage.d{align-items:stretch;justify-content:flex-start;padding-top:20px}
.dg{display:grid;grid-template-columns:1fr 1fr;gap:14px;width:100%}
@media(max-width:760px){.dg{grid-template-columns:1fr}}
.dg canvas{max-width:none;touch-action:pan-y;cursor:crosshair}
.kp{background:rgba(20,28,56,.5);border:1px solid var(--b);border-radius:12px;padding:14px}.kp.wide{grid-column:1/-1}
.kp h3{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--m);margin-bottom:10px}
.kr{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px solid rgba(130,150,255,.1)}.kr:last-child{border:0}
.gb{display:grid;grid-template-columns:90px 1fr 90px;align-items:center;gap:10px;margin:6px 0;font-size:13px}.gb i{height:10px;border-radius:6px;min-width:2px}.gb i.p{background:var(--g)}.gb i.n{background:var(--r)}.gb b{text-align:right}
input[type=password]{width:100%;background:var(--bg);border:1px solid var(--b);color:var(--t);padding:11px;border-radius:8px;font:inherit}
#sg [data-k=R]{border-left:4px solid #e63946}#sg [data-k=B]{border-left:4px solid #5b6178}#sg [data-k=G]{border-left:4px solid #1fbf75}
#rc{max-width:440px;background:none}
.rr{min-width:84px;height:84px;padding:0 6px;border-radius:50%;display:grid;place-items:center;font-size:38px;font-weight:800;border:4px solid #d4af37;background:#0b1020;box-shadow:0 0 30px rgba(212,175,55,.3)}.rr.R{background:#c1121f}.rr.B{background:#14161f}.rr.G{background:#0a8f4f}
.rh{display:flex;gap:6px;min-height:26px;flex-wrap:wrap;justify-content:center}.rh i{font-style:normal;font-size:12px;font-weight:700;min-width:26px;height:26px;border-radius:50%;display:grid;place-items:center;border:1px solid #d4af37}
.pcs{display:flex;gap:6px;flex-wrap:wrap}.pcard{width:50px;height:70px;background:#f4f6fb;color:#111;border-radius:8px;display:inline-grid;place-items:center;font-weight:800;font-size:17px}.pcard.r{color:#d11a3a}.pcard.b{background:#1b2440;color:#8393b8;font-size:26px}
.pk{position:relative;width:100%;max-width:920px}
.pk-top{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;font-weight:700;color:var(--m);font-size:13px;margin-bottom:10px}
.pk-top b{color:#ffe27a}
.pk-felt{position:relative;width:100%;aspect-ratio:16/10;border-radius:50%;background:radial-gradient(ellipse at 50% 40%,#23945e 0%,#17704a 55%,#0c4129 100%);border:14px solid #6b4424;box-shadow:inset 0 0 70px rgba(0,0,0,.6),inset 0 0 0 3px rgba(255,226,122,.25),0 0 50px rgba(61,245,176,.15)}
.pk-center{position:absolute;left:50%;top:48%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:8px;width:72%}
.pk-board{display:flex;gap:6px;justify-content:center}
.pc{width:clamp(34px,6vw,54px);aspect-ratio:5/7;background:#f7f9ff;color:#111;border-radius:7px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;box-shadow:0 4px 10px rgba(0,0,0,.45);animation:deal .4s ease-out both;line-height:1}
.pc b{font-size:clamp(14px,2.4vw,20px)}.pc i{font-style:normal;font-size:clamp(12px,2vw,18px)}
.pc.red{color:#d11a3a}
.pc.back{background:repeating-linear-gradient(45deg,#1d2b6b 0 6px,#2a3d8f 6px 12px);border:2px solid #c9d3ff;box-shadow:0 4px 10px rgba(0,0,0,.45)}
.pc.empty{background:rgba(0,0,0,.18);border:2px dashed rgba(255,255,255,.2);box-shadow:none;animation:none}
@keyframes deal{from{transform:translateY(-16px) scale(.85);opacity:0}}
.pk-pot{background:rgba(0,0,0,.5);border:1px solid #d4af37;color:#ffe27a;border-radius:99px;padding:4px 16px;font-weight:800}
.pk-msg{color:#fff;font-weight:700;text-align:center;font-size:clamp(11px,1.6vw,14px);min-height:20px;text-shadow:0 1px 3px #000;max-width:95%}
.pk-seat{position:absolute;transform:translate(-50%,-50%);width:clamp(84px,15%,140px);text-align:center;transition:left .5s,top .5s}
.pk-seat.dim{opacity:.45}
.pk-cards{display:flex;justify-content:center;gap:4px;margin-bottom:4px;min-height:36px}
.pk-cards .pc{width:clamp(24px,3.6vw,32px)}
.pk-cards .pc b{font-size:12px}.pk-cards .pc i{font-size:11px}
.pk-name{background:rgba(0,0,0,.6);border-radius:8px;padding:4px 6px;font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#fff}
.pk-seat.me .pk-name{border:1px solid var(--g)}
.pk-stack{color:#ffe27a;font-weight:800;font-size:13px;text-shadow:0 1px 2px #000;margin-top:2px}
.pk-seat.turn .pk-name{box-shadow:0 0 0 2px var(--g),0 0 18px var(--g)}
.pk-seat.win .pk-name{box-shadow:0 0 0 2px #ffe27a,0 0 24px #ffe27a}
.pk-bet{position:absolute;left:50%;bottom:-26px;transform:translateX(-50%);background:#ffe27a;color:#4a3300;border-radius:99px;padding:1px 9px;font-size:12px;font-weight:800;white-space:nowrap}
.pk-gain{position:absolute;left:50%;top:-6px;transform:translateX(-50%);color:#ffe27a;font-weight:900;font-size:20px;text-shadow:0 2px 4px #000;animation:floatup 2.2s ease-out forwards;pointer-events:none;white-space:nowrap}
@keyframes floatup{0%{opacity:0;transform:translate(-50%,10px)}15%{opacity:1}100%{opacity:0;transform:translate(-50%,-50px)}}
.tg{background:#3a2c7a;border-radius:4px;padding:0 4px;font-size:10px;color:#fff}
.pk-bar{margin-top:14px;display:grid;gap:8px}
.pk-info{color:var(--m);font-size:13px;text-align:center}
.pk-acts{display:flex;gap:8px;flex-wrap:wrap}
.pk-acts button{flex:1 1 120px;padding:14px;font-weight:800;font-size:16px;color:#fff}
.b-fold{background:#7a1e2c}.b-call{background:#1fbf75;color:#04210a !important}.b-raise{background:#d4af37;color:#2b1d00 !important}.b-allin{background:#6b3fd1}.b-ghost{background:var(--p2)}
.pk-raise{display:grid;gap:6px}.pk-q{display:flex;gap:6px}.pk-q button{flex:1;background:var(--p2);padding:8px}
.pk-rr{display:flex;gap:8px;align-items:center}.pk-rr input[type=text]{width:110px}.pk-rr input[type=range]{flex:1}
.pk-err{color:var(--r);font-weight:700;text-align:center;margin-bottom:6px}
.pk-over{position:absolute;inset:0;background:rgba(4,6,12,.82);display:grid;place-items:center;border-radius:14px;z-index:5;padding:12px;overflow:auto}
.pk-card{background:#0f1530;border:1px solid #d4af37;border-radius:14px;padding:20px;text-align:center;max-width:560px;width:100%}
.pk-card h2{color:#ffe27a;margin-bottom:6px}
.pk-trophy{font-size:48px}
.pk-win{font-size:26px;font-weight:900;color:#fff;margin:4px 0}
.pk-lb{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}
.pk-lb th{color:var(--m);text-align:left;padding:6px;border-bottom:1px solid var(--b)}
.pk-lb td{padding:6px;border-bottom:1px solid rgba(130,150,255,.1);text-align:left}
.pk-lb tr.gold td{color:#ffe27a;font-weight:800}
.pos{color:var(--g)}.neg{color:var(--r)}
.pk-card .b-raise{margin-top:8px;padding:12px 26px;font-weight:800}
.hf{position:relative;width:100%;min-height:520px;border-radius:14px;overflow:hidden;background:radial-gradient(ellipse at 50% 30%,#1b2550 0%,#07091a 70%)}
.hf-cv{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:3}
.hf-intro{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;z-index:2;text-align:center}
.hf-spot{position:absolute;left:50%;top:42%;width:480px;height:480px;max-width:110%;transform:translate(-50%,-50%);background:radial-gradient(circle,rgba(255,226,122,.38),transparent 62%);animation:hfPulse 2.4s ease-in-out infinite}
@keyframes hfPulse{0%,100%{opacity:.6;transform:translate(-50%,-50%) scale(1)}50%{opacity:1;transform:translate(-50%,-50%) scale(1.08)}}
.hf-title{font-size:clamp(30px,8vw,76px);font-weight:900;letter-spacing:.12em;color:#ffe27a;text-shadow:0 0 24px rgba(255,210,60,.7);position:relative}
.hf-title span{display:inline-block;opacity:0;transform:translateY(-40px) scale(1.6);animation:hfLetter .6s cubic-bezier(.2,.9,.3,1.3) forwards}
@keyframes hfLetter{to{opacity:1;transform:none}}
.hf-trophy{font-size:clamp(70px,14vw,110px);position:relative;opacity:0;animation:hfTrophy 1s .9s cubic-bezier(.2,.9,.3,1.4) forwards,hfBob 2.4s 2s ease-in-out infinite;filter:drop-shadow(0 0 30px #ffd23f)}
@keyframes hfTrophy{from{transform:scale(0) rotate(-180deg);opacity:0}to{transform:none;opacity:1}}
@keyframes hfBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
.hf-sub{color:var(--m);letter-spacing:.14em;text-transform:uppercase;font-size:13px;opacity:0;animation:hfFadeIn .8s 1.6s forwards}
@keyframes hfFadeIn{to{opacity:1}}
.hf-skip{position:absolute;bottom:14px;right:14px;opacity:.85;z-index:4}
.hf-list{position:relative;z-index:2;padding:26px 18px;animation:hfFadeIn .6s forwards;opacity:0}
.hf-h{text-align:center;color:#ffe27a;letter-spacing:.22em;font-size:clamp(22px,4vw,34px);text-shadow:0 0 20px rgba(255,210,60,.6);margin-bottom:20px}
.hf-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px;justify-items:center}
.hf-card{width:100%;max-width:300px;background:linear-gradient(160deg,rgba(255,226,122,.2),rgba(20,28,56,.9));border:1px solid #d4af37;border-radius:16px;padding:22px 16px;text-align:center;box-shadow:0 0 34px rgba(255,210,60,.2);opacity:0;animation:hfCard .8s cubic-bezier(.2,.9,.3,1.2) forwards}
@keyframes hfCard{from{opacity:0;transform:translateY(34px) scale(.9)}to{opacity:1;transform:none}}
.hf-medal{font-size:44px}
.hf-name{font-size:26px;font-weight:900;color:#fff;margin:8px 0 4px;word-break:break-word;text-shadow:0 0 14px rgba(255,226,122,.5)}
.hf-t{color:#ffe27a;font-weight:700}
.hf-u{color:var(--m);font-size:13px;margin-top:2px}
.hf-tag{margin-top:12px;display:inline-block;background:linear-gradient(90deg,#d4af37,#ffe27a);color:#2b1d00;border-radius:99px;padding:3px 14px;font-weight:900;font-size:12px;letter-spacing:.12em}

.wh{display:flex;flex-direction:column;align-items:center;gap:12px}
.wh-box{position:relative;width:320px;height:320px;max-width:86vw;max-height:86vw}
.wh-box canvas{display:block;border-radius:50%;box-shadow:0 0 0 6px #14204a,0 0 40px rgba(255,210,60,.25)}
.wh-ptr{position:absolute;left:50%;top:-8px;transform:translateX(-50%);width:0;height:0;border-left:14px solid transparent;border-right:14px solid transparent;border-top:26px solid #ffe27a;filter:drop-shadow(0 3px 4px rgba(0,0,0,.6))}
.wh-res{font-size:18px;font-weight:800;min-height:26px;text-align:center}
.wh-pick{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.wh-pick button{flex:1 1 30%;display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 4px;border-radius:12px;border:1px solid rgba(255,255,255,.12)}
.wh-pick button i{width:22px;height:22px;border-radius:50%;background:var(--c);box-shadow:0 0 12px var(--c);display:block}
.wh-pick button small{color:var(--m);font-weight:700}
.wh-pick button.on{border-color:var(--c);box-shadow:0 0 0 2px var(--c) inset}
.dr-row{display:flex;gap:14px;justify-content:center;margin:12px 0}
.die{width:72px;height:72px;border-radius:14px;background:linear-gradient(145deg,#ffffff,#d9e0f2);color:#14161f;font-size:52px;line-height:1;display:grid;place-items:center;box-shadow:0 8px 18px rgba(0,0,0,.5),inset 0 -4px 0 rgba(0,0,0,.12)}
.sum-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:8px 0}
.sum-grid button{padding:8px 2px;font-weight:800;display:flex;flex-direction:column;align-items:center;gap:2px}
.sum-grid button small{font-size:10px;color:var(--m);font-weight:700}
.sum-grid button.on{background:linear-gradient(90deg,#d4af37,#ffe27a);color:#2b1d00;border-color:transparent}
.fb{display:flex;flex-direction:column;gap:8px}
.fb-hd{display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:15px}
.fb-hd b{font-size:40px;font-weight:900;color:#fff;text-shadow:0 0 16px rgba(255,226,122,.45)}
.fb-min{text-align:center;color:#ffe27a;font-weight:800;letter-spacing:.05em}
.fb-pitch{position:relative;height:90px;border-radius:12px;border:2px solid rgba(255,255,255,.55);background:repeating-linear-gradient(90deg,#1f7a3d 0 46px,#23893f 46px 92px);overflow:hidden}
.fb-pitch::before{content:'';position:absolute;left:50%;top:0;bottom:0;border-left:2px solid rgba(255,255,255,.5)}
.fb-pitch b{position:absolute;top:50%;left:0;transform:translate(-50%,-50%);font-size:24px;transition:left .07s linear}
.fb-log{max-height:120px;overflow:auto;display:flex;flex-direction:column;gap:4px}
.fb-g{padding:6px 10px;border-radius:8px;background:rgba(61,245,176,.12);border:1px solid rgba(61,245,176,.3);font-weight:700;font-size:13px}
.sc{display:flex;flex-direction:column;align-items:center;gap:10px}
.sc-hd{font-weight:800;font-size:16px;text-align:center;min-height:24px}
.sc-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;width:min(300px,84vw)}
.sc-c{position:relative;aspect-ratio:1;border-radius:14px;background:linear-gradient(145deg,#fffef5,#e9e4c8);display:grid;place-items:center;font-size:40px;box-shadow:0 6px 14px rgba(0,0,0,.35);transition:box-shadow .3s,transform .3s}
.sc-c.hit{box-shadow:0 0 0 3px #ffd23f,0 0 26px #ffd23f;transform:scale(1.04)}
.sc-c .cov{position:absolute;inset:0;border-radius:14px;background:repeating-linear-gradient(45deg,#c7ccd9 0 8px,#aeb5c6 8px 16px);display:grid;place-items:center;color:#4a5068;font-weight:900;font-size:26px;cursor:pointer;transition:opacity .3s,transform .3s}
.sc-c .cov:hover{filter:brightness(1.08)}
.sc-c .cov.off{opacity:0;transform:scale(.92);pointer-events:none}
.sc-tab{display:grid;gap:4px;margin:8px 0}
.sc-tab div{display:grid;grid-template-columns:1fr auto auto;gap:8px;align-items:center;padding:6px 10px;border-radius:8px;background:rgba(255,255,255,.04)}
.sc-tab b{color:#ffe27a}
.sc-tab small{color:var(--m)}
.pf{display:grid;gap:14px}
.pf-hero{display:flex;gap:16px;align-items:center;background:linear-gradient(135deg,rgba(255,226,122,.16),rgba(20,28,56,.92));border:1px solid #d4af37;border-radius:16px;padding:18px;box-shadow:0 0 30px rgba(255,210,60,.12)}
.pf-av{width:88px;height:88px;border-radius:50%;display:grid;place-items:center;font-size:46px;background:radial-gradient(circle at 35% 30%,#3a4f9a,#0b1020);border:2px solid #ffe27a;flex:none}
.pf-who{min-width:0}
.pf-title{font-size:12px;letter-spacing:.14em;color:#ffe27a;font-weight:800;text-transform:uppercase}
.pf-name{font-size:28px;font-weight:900;color:#fff;word-break:break-word}
.pf-av-grid{display:grid;grid-template-columns:repeat(8,1fr);gap:6px}
.pf-av-grid button{font-size:22px;padding:6px 0}
.pf-av-grid button.on{border-color:#ffe27a;box-shadow:0 0 0 2px #ffe27a inset}
.pf-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.pf-stat{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);border-radius:12px;padding:12px}
.pf-stat small{color:var(--m);font-size:11px;letter-spacing:.08em}
.pf-stat b{display:block;font-size:19px;margin-top:4px;word-break:break-word}
.pf-badges{display:flex;flex-wrap:wrap;gap:8px}
.pf-badge{padding:6px 12px;border-radius:99px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);font-size:13px;color:var(--m)}
.pf-badge.on{background:linear-gradient(90deg,#d4af37,#ffe27a);color:#2b1d00;font-weight:800;border-color:transparent}
:root{--bg:#0a0a0c;--p:rgba(18,18,22,.92);--p2:rgba(38,38,46,.95);--t:#f4ecd8;--m:#a79f8a;--g:#d4af37;--w:#3fd47a;--r:#e0303f;--c:#d4af37;--b:rgba(212,175,55,.35)}
body{background:radial-gradient(ellipse at 50% -10%,#0f4a2a 0%,transparent 55%),linear-gradient(180deg,#0b0b0e,#050506);color:var(--t);background-attachment:fixed}
header{background:linear-gradient(180deg,#1a0a0a,#0a0a0c);border-bottom:2px solid #d4af37;box-shadow:0 4px 24px rgba(0,0,0,.6)}
header .logo{color:#f4ecd8;letter-spacing:.14em}
header .logo b{color:#d4af37;text-shadow:0 0 14px rgba(212,175,55,.5)}
.bal{background:#000;border:1px solid #d4af37;color:#e8c766;box-shadow:inset 0 0 12px rgba(212,175,55,.25)}
.ghost,#rst{background:linear-gradient(180deg,#2a2a31,#17171c);border:1px solid #5a4a1f;color:#f4ecd8;font-weight:700}
.ghost:hover{background:linear-gradient(180deg,#3a3a44,#22222a);border-color:#d4af37}
nav button{background:linear-gradient(180deg,#1d1d24,#0e0e12);border:1px solid #5a4a1f;color:#f4ecd8}
nav button.on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c;border-color:#f4ecd8;box-shadow:0 0 18px rgba(212,175,55,.45)}
.panel,.stage{background:linear-gradient(180deg,rgba(24,24,30,.96),rgba(10,10,14,.96));border:1px solid #5a4a1f;box-shadow:0 0 0 1px #000,0 18px 50px rgba(0,0,0,.6),inset 0 1px 0 rgba(212,175,55,.15);border-radius:14px}
label{color:#d4af37;letter-spacing:.1em}
input[type=text]{background:#050507;border:1px solid #5a4a1f;color:#f4ecd8}
input:focus{outline:2px solid #d4af37;outline-offset:0}
input[type=range]{accent-color:#d4af37}
.seg button{background:#111116;border:1px solid #3a3322;color:#f4ecd8}
.seg .on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c;border-color:#f4ecd8}
.go{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c;box-shadow:0 4px 0 #5e4a14,0 0 22px rgba(212,175,55,.35);font-size:17px;letter-spacing:.08em;text-transform:uppercase;border-radius:10px}
.go:active{box-shadow:0 1px 0 #5e4a14}
.w{color:#3fd47a}.l{color:#e0303f}
.chip{background:#111;border:1px solid #d4af37;color:#e8c766}
canvas{background:#050507;border:1px solid #3a3322}
.tile{background:linear-gradient(180deg,#26262e,#141418);border-bottom:4px solid #000;color:#f4ecd8}
.tile.s{background:linear-gradient(180deg,#0f5a2e,#063a1c);border-color:#d4af37;color:#f4ecd8}
.tile.x{background:linear-gradient(180deg,#6b0f18,#3a0509);border-color:#e0303f}
.bar{background:#8b1a22}.bar i{background:#0f6b3a}.bar u{background:#e8c766;box-shadow:0 0 10px #d4af37}
.reel{background:linear-gradient(180deg,#f4ecd8,#d8ccb0);border:2px solid #d4af37}
.card{background:linear-gradient(160deg,#fbf6e8,#e6dcc0);box-shadow:0 0 30px rgba(212,175,55,.35)}
.coin{background:radial-gradient(circle at 30% 30%,#f4e3a1,#d4af37 55%,#8a6a16);border-color:#f4ecd8;color:#2a1c00;box-shadow:0 0 50px rgba(212,175,55,.4)}
.sb{background:linear-gradient(180deg,#1d1d24,#0e0e12);border:1px solid #5a4a1f;color:#f4ecd8}
.sb.on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c;border-color:#f4ecd8}
.hero h1{color:#f4ecd8;text-shadow:0 2px 0 #000,0 0 30px rgba(212,175,55,.25)}
.hero h1 b{color:#d4af37;text-shadow:0 2px 0 #000,0 0 22px rgba(212,175,55,.5)}
.hero p,.hl{color:#a79f8a}
.gc{background:linear-gradient(160deg,var(--gc),var(--gc2))!important;border:1px solid #d4af37!important;color:#f4ecd8!important;box-shadow:0 6px 18px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.08);position:relative;overflow:hidden}
.gc::after{content:'';position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,#e8c766,transparent)}
.gc:hover{box-shadow:0 0 26px rgba(212,175,55,.45);transform:translateY(-3px)}
.gc b{color:#f4ecd8}.gc small{color:#c9bd9a}.gc span{filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))}
.kp{background:linear-gradient(180deg,#17171d,#0c0c10);border:1px solid #3a3322}
.kp h3{color:#d4af37}
.kr{border-bottom:1px solid rgba(212,175,55,.12)}
.kr b{color:#f4ecd8}
.kr.me{background:rgba(212,175,55,.12);color:#e8c766}
.stats{color:#a79f8a}
.wh-pick button{background:linear-gradient(180deg,#1d1d24,#0e0e12);border:1px solid #3a3322;color:#f4ecd8}
.wh-pick button.on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c;border-color:#f4ecd8}
.wh-pick button small{color:#c9bd9a}
.wh-box canvas{box-shadow:0 0 0 5px #d4af37,0 0 0 8px #000,0 0 40px rgba(212,175,55,.35)}
.die{background:linear-gradient(145deg,#fbf6e8,#d8ccb0);border:1px solid #d4af37;color:#0a0a0c}
.sum-grid button{background:linear-gradient(180deg,#1d1d24,#0e0e12);border:1px solid #3a3322;color:#f4ecd8}
.sum-grid button small{color:#a79f8a}
.sum-grid button.on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c}
.fb-pitch{background:repeating-linear-gradient(90deg,#0f5a2e 0 46px,#0c4a26 46px 92px);border:2px solid #f4ecd8}
.fb-hd b{color:#e8c766;text-shadow:0 0 14px rgba(212,175,55,.5)}
.fb-min{color:#d4af37}
.fb-g{background:rgba(15,90,46,.5);border:1px solid #3fd47a;color:#f4ecd8}
.sc-c{background:linear-gradient(145deg,#fbf6e8,#d8ccb0);border:1px solid #d4af37}
.sc-c.hit{box-shadow:0 0 0 3px #e0303f,0 0 26px #d4af37}
.sc-c .cov{background:repeating-linear-gradient(45deg,#2a2a31 0 10px,#1a1a20 10px 20px);color:#d4af37;border:1px solid #d4af37}
.sc-hd{color:#d4af37}
.sc-tab div{background:#0c0c10;border:1px solid #3a3322}
.sc-tab b{color:#e8c766}
.pf-hero{background:linear-gradient(135deg,#1a0a0a,#0b1f14);border:1px solid #d4af37;box-shadow:0 0 36px rgba(212,175,55,.2)}
.pf-av{background:radial-gradient(circle at 35% 30%,#2a2a31,#050507);border:2px solid #d4af37}
.pf-title{color:#d4af37}
.pf-stat{background:#0c0c10;border:1px solid #3a3322}
.pf-stat b{color:#f4ecd8}
.pf-badge{background:#0c0c10;border:1px solid #3a3322;color:#a79f8a}
.pf-badge.on{background:linear-gradient(90deg,#e8c766,#a8862a);color:#0a0a0c;border-color:transparent}
.pf-av-grid button{background:linear-gradient(180deg,#1d1d24,#0e0e12);border:1px solid #3a3322}
.pf-av-grid button.on{border-color:#d4af37;box-shadow:0 0 12px #d4af37}
.live{color:#d4af37;text-shadow:0 0 8px rgba(212,175,55,.6)}
#globe{opacity:.35}

.hf-cv{max-width:none!important;width:100%!important;height:100%!important;background:transparent!important;border:0!important;box-shadow:none!important}
.hf{background:radial-gradient(ellipse at 50% 30%,#3a0a10 0%,#0a0a0c 70%)!important}
.ttl{display:inline-block;background:linear-gradient(90deg,#e8c766,#a8862a);color:#0a0a0c;border-radius:6px;padding:0 6px;font-size:11px;font-weight:900;letter-spacing:.04em;margin-right:6px;vertical-align:1px}
.adm-row{display:grid;grid-template-columns:1fr 1.2fr auto;gap:8px;align-items:center;padding:8px 0;border-bottom:1px solid rgba(212,175,55,.15)}
.adm-who b{display:block;color:#f4ecd8}.adm-who small{color:#a79f8a}
@media(max-width:600px){.adm-row{grid-template-columns:1fr}}
html{background:#0a0a0c}

.adm-top{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:12px}
.adm-top h3{margin:0}
.adm-tabs{display:flex;gap:6px;flex-wrap:wrap}
.adm-tabs button.on{background:linear-gradient(180deg,#e8c766,#a8862a);color:#0a0a0c}
.adm-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-bottom:14px}
.adm-stat{background:#0c0c10;border:1px solid #3a3322;border-radius:10px;padding:10px}
.adm-stat small{color:#a79f8a;font-size:11px;letter-spacing:.08em}
.adm-stat b{display:block;font-size:20px;margin-top:4px}
.adm-h{color:#d4af37;margin:6px 0}
.adm-row{display:grid;grid-template-columns:1.4fr 1fr;gap:8px;align-items:center;padding:10px 0;border-bottom:1px solid rgba(212,175,55,.15)}
.adm-who b{display:block;color:#f4ecd8}.adm-who small{color:#a79f8a}.adm-who em{color:#e0303f;font-style:normal}
.adm-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#3fd47a;margin-right:6px;box-shadow:0 0 8px #3fd47a}
.adm-btns{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:6px}
.adm-del{color:#ff8a8a!important}
@media(max-width:600px){.adm-row{grid-template-columns:1fr}}

:root{--noise:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='420' height='420'><filter id='n' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='.028 .034' numOctaves='2' seed='7' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 .78  0 0 0 0 .3  0 0 0 16 -12.4'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
body::before{content:'';position:fixed;inset:0;background-image:var(--noise);background-size:420px 420px;opacity:.85;pointer-events:none;z-index:0}

.pm{display:flex;flex-direction:column;align-items:center;gap:12px;width:100%}
.pm-stage{position:relative;height:300px;width:100%;display:grid;place-items:center}
.pm-b{width:200px;height:270px;transform-origin:50% 92%;transition:transform .35s cubic-bezier(.2,.9,.3,1.5),filter .35s;filter:drop-shadow(0 16px 24px rgba(0,0,0,.6))}
.pm-b.pm-pop{transition:transform .25s,opacity .4s;transform:scale(1.7)!important;opacity:0}
.pm-burst{position:absolute;font-size:44px;font-weight:900;color:#ffd23f;text-shadow:0 0 20px #e0303f;pointer-events:none}
.pm-bar{width:min(360px,80vw);height:10px;border-radius:9px;background:#14141a;border:1px solid #3a3322;overflow:hidden}
.pm-bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#3fd47a,#ffd23f,#e0303f);transition:width .35s}
.pm-cash{width:100%;margin-top:8px}
.dt{width:min(400px,92vw);display:flex;flex-direction:column;gap:6px}
.dt-row{display:grid;gap:8px;align-items:center;padding:4px 6px;border-radius:10px}
.dt-row.cur{background:rgba(255,210,63,.07);box-shadow:inset 0 0 0 1px rgba(255,210,63,.35)}
.dt-m{font-weight:800;color:#d4af37;font-size:14px}
.dt-row.done .dt-m{color:#3fd47a}
.dt-t{height:44px;border-radius:10px;font-size:22px;border:1px solid #3a3322;background:linear-gradient(180deg,#26262e,#141418);color:#fff;display:grid;place-items:center}
.dt-t.ac{border-color:#ffd23f;cursor:pointer;animation:dtPulse 1.2s infinite}
.dt-t.ac:hover{background:linear-gradient(180deg,#5a4a1f,#2a2410)}
.dt-t.ok{background:linear-gradient(180deg,#0f5a2e,#063a1c);border-color:#3fd47a}
.dt-t.bad{background:linear-gradient(180deg,#6b0f18,#3a0509);border-color:#e0303f}
.dt-t.dim,.dt-t.off{opacity:.4}
@keyframes dtPulse{50%{box-shadow:0 0 22px rgba(255,210,63,.85)}}
.bj{width:100%;max-width:520px}
.bj-felt{background:radial-gradient(ellipse at 50% 40%,#0f6b3a,#063a1f 70%);border:6px solid #3a2410;border-radius:200px 200px 24px 24px;padding:24px 20px;box-shadow:inset 0 0 40px rgba(0,0,0,.6),0 10px 30px rgba(0,0,0,.6);display:flex;flex-direction:column;gap:10px;align-items:center;min-height:330px;justify-content:center}
.bj-lbl{color:#f4ecd8;font-weight:800;letter-spacing:.1em;font-size:12px}
.bj-lbl span{color:#ffd23f;margin-left:6px}
.bj-hand{display:flex;gap:8px;min-height:104px;align-items:center;flex-wrap:wrap;justify-content:center}
.bj-card{width:66px;height:94px;border-radius:9px;background:#fbf6e8;color:#111;display:flex;flex-direction:column;justify-content:space-between;padding:6px;box-shadow:0 6px 12px rgba(0,0,0,.5);font-weight:900;animation:bjDeal .35s ease-out}
.bj-card b{font-size:20px}
.bj-card i{font-style:normal;font-size:22px;align-self:flex-end}
.bj-card.red{color:#c81b2a}
.bj-back{background:repeating-linear-gradient(45deg,#7a1020 0 8px,#5a0a18 8px 16px);border:3px solid #fbf6e8}
@keyframes bjDeal{from{transform:translateY(-30px) scale(.8);opacity:0}}
.bj-res{font-weight:900;font-size:18px;min-height:24px;color:#fbf6e8;text-align:center}
.bj-res.w{color:#3fd47a}.bj-res.l{color:#ff5c6c}
.bj-btns{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0}
.lb{width:100%;max-width:760px;display:flex;flex-direction:column;gap:14px}
.lb-head{display:flex;justify-content:space-between;align-items:center;gap:10px}
.lb-head h2{margin:0;font-size:28px;letter-spacing:.1em;color:#f4ecd8;text-transform:uppercase}
.lb-head small{color:#a79f8a}
.lb-live{padding:6px 12px;border-radius:99px;border:1px solid #5a4a1f;color:#a79f8a;font-weight:800;font-size:12px;letter-spacing:.1em;white-space:nowrap}
.lb-live.on{border-color:#3fd47a;color:#3fd47a;box-shadow:0 0 14px rgba(63,212,122,.35)}
.lb-podium{display:grid;grid-template-columns:1fr 1.25fr 1fr;gap:10px;align-items:end;margin-top:4px}
.lb-pod{border-radius:14px;padding:14px 10px;text-align:center;background:linear-gradient(180deg,#1d1d24,#0c0c10);border:1px solid #3a3322;min-width:0}
.lb-p1{padding-top:26px;background:linear-gradient(180deg,#5a4510,#16110a);border-color:#f4c542;box-shadow:0 0 30px rgba(244,197,66,.3)}
.lb-p2{background:linear-gradient(180deg,#3a3f4a,#101216);border-color:#c0c8d6}
.lb-p3{background:linear-gradient(180deg,#4a2a14,#140b06);border-color:#c87a3a}
.lb-medal{font-size:34px}
.lb-pn{font-weight:900;color:#f4ecd8;margin-top:6px;word-break:break-word}
.lb-pv{color:#e8c766;font-weight:800;margin-top:4px;font-variant-numeric:tabular-nums}
.lb-pod.me{outline:2px solid #d4af37}
.lb-pod.empty{opacity:.3;display:grid;place-items:center;font-size:26px;font-weight:900;color:#a79f8a}
.lb-list{display:flex;flex-direction:column;gap:6px}
.lb-row{display:grid;grid-template-columns:36px 1fr 1.1fr auto;gap:12px;align-items:center;padding:10px 14px;border-radius:10px;background:linear-gradient(90deg,#17171d,#0c0c10);border:1px solid #2a2418;animation:lbIn .45s both}
.lb-rk{font-weight:900;color:#a79f8a;font-variant-numeric:tabular-nums}
.lb-rn{font-weight:700;color:#f4ecd8;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-bar{height:8px;border-radius:6px;background:#050507;overflow:hidden;border:1px solid #2a2418}
.lb-bar i{display:block;height:100%;background:linear-gradient(90deg,#8a6a16,#e8c766);box-shadow:0 0 10px rgba(232,199,102,.6);border-radius:6px}
.lb-rv{color:#e8c766;font-variant-numeric:tabular-nums;font-weight:800}
.lb-row.me{border-color:#d4af37;background:linear-gradient(90deg,rgba(212,175,55,.16),#0c0c10)}
.lb-name{padding:12px}
@keyframes lbIn{from{opacity:0;transform:translateX(-12px)}}
@media(max-width:600px){.lb-row{grid-template-columns:28px 1fr auto}.lb-bar{display:none}.lb-head h2{font-size:22px}}

/* ---- Casino look ---- */
body{background:radial-gradient(ellipse at 50% -10%,#3a0a10 0%,#12060a 50%,#050203 100%)!important}
.kp{border-color:#7a5c12!important}
h1,h2,h3{text-shadow:0 0 14px rgba(255,190,60,.35)}
.go{background:linear-gradient(180deg,#ffe27a,#c9961c 55%,#8a5e0c)!important;color:#1a0d02!important;border:1px solid #ffd76a!important;font-weight:800;box-shadow:0 4px 14px rgba(212,160,40,.35)}
.cab{position:relative;width:min(460px,100%);margin:0 auto;padding:18px 20px 16px;background:linear-gradient(180deg,#2a0d12,#12060a);border:3px solid #d4af37;border-radius:22px;box-shadow:0 0 0 2px #7a5c12,0 18px 40px rgba(0,0,0,.6),inset 0 0 30px rgba(212,175,55,.15)}
.mq{font:800 14px/1 Georgia,serif;letter-spacing:.22em;color:#ffd76a;text-align:center;padding:11px 6px;margin-bottom:14px;border-radius:12px;background:linear-gradient(90deg,#5c0010,#a5121f,#5c0010);text-shadow:0 0 8px #ffb300;box-shadow:inset 0 0 0 1px #d4af37}
.slrow{display:flex;align-items:center;justify-content:center;gap:16px}
.cab .reels{gap:10px}
.cab .reel{width:98px;height:118px;font-size:52px;background:linear-gradient(180deg,#fdf6e3,#d9ccab);border:3px solid #d4af37;box-shadow:inset 0 12px 18px rgba(0,0,0,.25),inset 0 -12px 18px rgba(0,0,0,.25)}
.reel.sp{filter:blur(2px)}
.cab.hit{animation:hit .5s ease-in-out 3}
@keyframes hit{50%{box-shadow:0 0 0 2px #ffd76a,0 0 60px #ffb300}}
.lev{position:relative;width:40px;height:150px;flex:0 0 40px;cursor:grab;touch-action:none;user-select:none}
.lev.drag{cursor:grabbing}
.lev .rod{position:absolute;left:16px;top:24px;width:8px;height:100px;background:linear-gradient(90deg,#777,#eee,#777);border-radius:4px}
.lev .base{position:absolute;left:4px;top:116px;width:32px;height:22px;border-radius:8px;background:radial-gradient(#f0d070,#7a5c12)}
.lev .ball{position:absolute;left:0;top:0;width:40px;height:40px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ff8a8a,#c4001a 55%,#4a0006);box-shadow:0 4px 8px rgba(0,0,0,.5);transition:transform .25s}
.lev.drag .ball{transition:none}

/* ---- Neon casino theme (overstyrer alt over) ---- */
:root{--bg:#0a0214;--p:rgba(28,8,44,.9);--p2:rgba(60,18,80,.85);--t:#fff4e0;--m:#c9a6d9;--g:#ffc83d;--r:#ff2e7e;--b:rgba(255,200,61,.35)}
body{background:radial-gradient(ellipse at 50% -10%,#5a0f6e 0%,#1a0630 40%,#07010f 100%)!important}
body::before{opacity:.35!important}
header{background:linear-gradient(90deg,#2a0744,#5a0f5e,#2a0744)!important;border-bottom:2px solid #ffc83d!important;box-shadow:0 4px 24px rgba(255,46,126,.35)}
h1,h2,h3{background:linear-gradient(180deg,#fff6b0,#ffc83d 55%,#ff8a1f);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 0 8px rgba(255,160,40,.35))}
.panel{background:linear-gradient(180deg,rgba(60,14,84,.92),rgba(22,6,38,.95))!important;border:1px solid #ffc83d!important;box-shadow:0 0 0 1px #2a0744,0 0 40px rgba(255,46,126,.25)!important}
.kp{background:rgba(40,10,60,.7)!important;border:1px solid rgba(255,200,61,.4)!important}
.stage{position:relative;background:radial-gradient(ellipse at 50% 0%,var(--gA,#ff2e7e),transparent 65%),linear-gradient(180deg,var(--gB,#2c0850),#07010f)!important;border:3px solid #ffc83d!important;box-shadow:0 0 0 2px #7a1f8a,0 0 60px rgba(255,46,126,.35),inset 0 0 60px rgba(255,46,126,.18)!important}
.stage::before{content:"";position:absolute;inset:-6px;border-radius:20px;padding:9px;pointer-events:none;background:radial-gradient(circle,#fff6b0 0 2.5px,#ffb300 3.5px,transparent 5px) 0 0/22px 22px;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:bulbs 1.1s steps(2) infinite}
@keyframes bulbs{50%{filter:brightness(1.9) hue-rotate(25deg)}}
button{border-color:rgba(255,200,61,.45)!important;transition:box-shadow .2s,transform .1s}
button:hover:not(:disabled){box-shadow:0 0 16px rgba(255,200,61,.55)}
.go{background:linear-gradient(180deg,#ffe98a,#ffc83d 45%,#ff8a1f)!important;color:#2a0744!important;box-shadow:0 5px 0 #b8560c,0 0 24px rgba(255,200,61,.5)!important;font-weight:900;letter-spacing:.04em}
.go:active{transform:translateY(3px);box-shadow:0 2px 0 #b8560c!important}
.mq{background:linear-gradient(90deg,#8a0a4a,#ff2e7e,#8a0a4a)!important;color:#fff6b0!important;text-shadow:0 0 10px #ffc83d,0 0 2px #fff!important;animation:mqpulse 2s ease-in-out infinite}
@keyframes mqpulse{50%{box-shadow:inset 0 0 0 1px #d4af37,0 0 22px rgba(255,46,126,.7)}}
.cab{background:linear-gradient(180deg,#3a0c5a,#12031f)!important;border-color:#ffc83d!important}

.gm-head{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;box-sizing:border-box;font:800 15px/1 Georgia,serif;letter-spacing:.2em;text-transform:uppercase;color:#fff6b0;text-shadow:0 0 10px #ffc83d,0 0 2px #fff;padding:10px 14px;border-top:2px solid #ffc83d;border-bottom:2px solid #ffc83d;background:linear-gradient(90deg,transparent,rgba(0,0,0,.45),transparent);position:relative;z-index:1}
.gm-ic{font-size:20px;filter:drop-shadow(0 0 6px #ffc83d)}
.stage > .gm-head + *{position:relative;z-index:1}
</style>
</head>
<body>
<canvas id="globe"></canvas><div class="live" id="live"></div>
<header><div class="logo">CASINO <b>VON-GROVENFELT</b></div><div class="bal" id="bal"></div><button class="ghost" id="rst">Reset</button></header>
<nav id="nav"></nav>
<main>
<div class="panel">
<div style="display:grid;gap:6px"><button class="ghost sb" data-v="h">🏠 Hjem</button><button class="ghost sb" data-v="d">📊 Dashboard</button><button class="ghost sb" data-v="l">🏆 Toppliste</button><button class="ghost sb" data-v="p">♠ Poker</button><button class="ghost sb" data-v="f">🏛 Hall of Fame</button><button class="ghost sb" data-v="u">👤 Profil</button></div>
<div id="pg">
<label>Innsats</label><input type="text" id="bet" value="10.00" inputmode="decimal">
<div class="row" style="margin-top:6px"><button class="ghost" data-f=".5">½</button><button class="ghost" data-f="2">2×</button><button class="ghost" data-f="0">Maks</button></div>
<div id="ctrl"></div>
<button class="go" id="go"></button>
<div id="msg"></div><div class="stats" id="prof"></div>
<p class="stats" style="margin-top:14px">Kun lekepenger – ingen ekte verdi. Huset har alltid en liten fordel, som i virkeligheten.</p>
</div></div>
<div class="stage" id="stage"></div>
</main>
<script>
const $=s=>document.querySelector(s),$$=s=>document.querySelectorAll(s),C=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
let bal=1000,prof=0,cur,cleanup=()=>{},S={};
try{const v=parseFloat(localStorage.getItem('fs'));if(v>=0)bal=v}catch(e){}
const fmt=n=>n.toLocaleString('nb-NO',{minimumFractionDigits:2,maximumFractionDigits:2});
const setBal=()=>{$('#bal').textContent=fmt(bal)+' kr';try{localStorage.setItem('fs',bal)}catch(e){}};
const msg=(t,c)=>{$('#msg').textContent=t;$('#msg').className=c||''};
function take(){const b=parseFloat($('#bet').value.replace(',','.'));if(!(b>0))return msg('Ugyldig innsats','l'),0;if(b>bal+1e-9)return msg('Ikke nok saldo','l'),0;bal-=b;setBal();return b}
function chip(m){const h=$('#hist');if(!h)return;const c=document.createElement('span');c.className='chip';c.textContent=m.toFixed(2)+'×';c.style.color=m>=1?C('--g'):C('--m');h.prepend(c);while(h.children.length>9)h.lastChild.remove()}
function done(b,m){const w=b*m,n=w-b;bal+=w;prof+=n;setBal();
msg(n>=0?`+${fmt(n)} kr · ${m.toFixed(2)}×`:`−${fmt(-n)} kr · ${m.toFixed(2)}×`,n>=0?'w':'l');chip(m);ping(n>=0);rec(b,m,n);push(Math.abs(n)>=.005?{g:cur.n,n:+n.toFixed(2),m:+m.toFixed(2)}:null);
$('#prof').textContent='Profitt denne økten: '+(prof>=0?'+':'−')+fmt(Math.abs(prof))+' kr'}
const fresh=()=>({peak:1000,win:0,mult:0,n:0,w:0,wag:0,pr:0,top:[]});
let ST={cur:fresh(),all:fresh(),hist:[bal],g:{}};
try{const s=JSON.parse(localStorage.getItem('fs_st'));if(s&&s.cur&&s.all&&s.hist)ST=s}catch(e){}
ST.all.peak=Math.max(ST.all.peak,bal);ST.cur.peak=Math.max(ST.cur.peak,bal);
const saveSt=()=>{try{localStorage.setItem('fs_st',JSON.stringify(ST))}catch(e){}};
function rec(b,m,n){const gm=cur.n;for(const s of[ST.cur,ST.all]){s.n++;s.wag+=b;s.pr+=n;if(n>0)s.w++;s.peak=Math.max(s.peak,bal);s.mult=Math.max(s.mult,m);
if(n>0){s.win=Math.max(s.win,n);s.top.push({g:gm,n,m});s.top.sort((a,c)=>c.n-a.n);s.top.length=Math.min(5,s.top.length)}}
const g=ST.g[gm]=ST.g[gm]||{n:0,pr:0};g.n++;g.pr+=n;ST.hist.push(bal);if(ST.hist.length>300)ST.hist.shift();saveSt()}
let CR=0;
const nice=r=>{const p=10**Math.floor(Math.log10(r)),f=r/p;return(f<1.5?1:f<3?2:f<7?5:10)*p};
function chart(){const c=$('#dc');if(!c)return;const d=Math.min(2,devicePixelRatio||1),W=c.clientWidth||800,H=300;c.width=W*d;c.height=H*d;const x=c.getContext('2d');
const all=ST.hist,h=CR?all.slice(-CR):all,off=all.length-h.length,n0=v=>Math.round(v).toLocaleString('nb-NO'),gr=C('--g'),rd=C('--r'),mu=C('--m');
const draw=ci=>{x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,W,H);x.font='11px system-ui,sans-serif';x.textAlign='center';
if(h.length<2){x.fillStyle=mu;x.fillText('Spill noen runder for å se grafen',W/2,H/2);return}
const L=58,Rr=18,T=18,B=28,lo0=Math.min(...h,1000),hi0=Math.max(...h,1000),pd=(hi0-lo0||100)*.14,lo=lo0-pd,hi=hi0+pd,
X=i=>L+i/(h.length-1)*(W-L-Rr),Y=v=>T+(1-(v-lo)/(hi-lo))*(H-T-B),st=nice((hi-lo)/4);
x.lineWidth=1;x.textAlign='right';
for(let v=Math.ceil(lo/st)*st;v<=hi;v+=st){x.strokeStyle='rgba(130,150,255,.1)';x.beginPath();x.moveTo(L,Y(v));x.lineTo(W-Rr,Y(v));x.stroke();x.fillStyle=mu;x.fillText(n0(v),L-8,Y(v)+4)}
x.textAlign='center';x.fillStyle=mu;for(let k=0;k<5;k++){const i=Math.round(k*(h.length-1)/4);x.fillText('#'+(off+i),X(i),H-8)}
const y0=Y(1000);x.strokeStyle='rgba(223,230,255,.35)';x.setLineDash([5,5]);x.beginPath();x.moveTo(L,y0);x.lineTo(W-Rr,y0);x.stroke();x.setLineDash([]);
const pts=h.map((v,i)=>[X(i),Y(v)]),path=()=>{x.beginPath();x.moveTo(...pts[0]);for(let i=1;i<pts.length-1;i++)x.quadraticCurveTo(pts[i][0],pts[i][1],(pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2);x.lineTo(...pts[pts.length-1])};
const f=Math.min(1,Math.max(0,(y0-T)/(H-T-B)));
let g=x.createLinearGradient(0,T,0,H-B);g.addColorStop(0,'rgba(61,245,176,.38)');g.addColorStop(f,'rgba(61,245,176,0)');g.addColorStop(f,'rgba(255,77,109,0)');g.addColorStop(1,'rgba(255,77,109,.38)');
path();x.lineTo(X(h.length-1),y0);x.lineTo(X(0),y0);x.closePath();x.fillStyle=g;x.fill();
g=x.createLinearGradient(0,T,0,H-B);g.addColorStop(0,gr);g.addColorStop(f,gr);g.addColorStop(f,rd);g.addColorStop(1,rd);
path();x.strokeStyle=g;x.lineWidth=2.5;x.lineJoin='round';x.shadowColor='rgba(120,160,255,.45)';x.shadowBlur=12;x.stroke();x.shadowBlur=0;
const ip=h.indexOf(Math.max(...h)),last=h.length-1;
if(ip<last){x.fillStyle='#ffd23f';x.beginPath();x.arc(pts[ip][0],pts[ip][1],4,0,7);x.fill();x.textAlign=ip>last*.8?'right':'center';x.fillText('Topp '+n0(h[ip]),pts[ip][0],pts[ip][1]-10)}
const lp=pts[last];x.fillStyle='rgba(120,160,255,.3)';x.beginPath();x.arc(lp[0],lp[1],9,0,7);x.fill();x.fillStyle=h[last]>=1000?gr:rd;x.beginPath();x.arc(lp[0],lp[1],4.5,0,7);x.fill();
x.textAlign='right';x.fillText(n0(h[last])+' kr',lp[0]-12,lp[1]-8);
if(ci>=0){const p=pts[ci];x.strokeStyle='rgba(223,230,255,.5)';x.lineWidth=1;x.beginPath();x.moveTo(p[0],T);x.lineTo(p[0],H-B);x.stroke();x.fillStyle='#fff';x.beginPath();x.arc(p[0],p[1],5,0,7);x.fill();
const dv=ci?h[ci]-h[ci-1]:0,t1='Runde #'+(off+ci)+'  ·  '+fmt(h[ci])+' kr',t2=ci?(dv>=0?'+':'−')+fmt(Math.abs(dv))+' kr denne runden':'Start',
w=Math.max(x.measureText(t1).width,x.measureText(t2).width)+20,bx=Math.min(W-w-6,Math.max(6,p[0]-w/2)),by=T+4;
x.fillStyle='rgba(8,12,26,.94)';x.strokeStyle='rgba(130,150,255,.4)';x.fillRect(bx,by,w,40);x.strokeRect(bx,by,w,40);
x.textAlign='left';x.fillStyle='#dfe6ff';x.fillText(t1,bx+10,by+16);x.fillStyle=dv>=0?gr:rd;x.fillText(t2,bx+10,by+31)}};
draw(-1);
c.onpointermove=e=>{const r=c.getBoundingClientRect();draw(Math.max(0,Math.min(h.length-1,Math.round(((e.clientX-r.left)/r.width*W-58)/(W-76)*(h.length-1)))))};
c.onpointerleave=()=>draw(-1)}
function dash(){const pct=s=>s.n?(s.w/s.n*100).toFixed(1)+' %':'–',sg=v=>(v>=0?'+':'−')+fmt(Math.abs(v))+' kr';
const blk=(t,s)=>`<div class="kp"><h3>${t}</h3>${[['Høyeste saldo',fmt(s.peak)+' kr'],['Største gevinst',s.win?'+'+fmt(s.win)+' kr':'–'],['Høyeste multiplikator',s.mult?s.mult.toFixed(2)+'×':'–'],['Runder',s.n],['Seiersrate',pct(s)],['Totalt innsatt',fmt(s.wag)+' kr'],['Profitt',sg(s.pr)]].map(r=>`<div class="kr"><span>${r[0]}</span><b>${r[1]}</b></div>`).join('')}</div>`;
const top=(t,s)=>`<div class="kp"><h3>${t}</h3>${s.top.length?s.top.map((x,i)=>`<div class="kr"><span>${i+1}. ${x.g} · ${x.m.toFixed(2)}×</span><b class="w">+${fmt(x.n)} kr</b></div>`).join(''):'<div class="stats">Ingen gevinster ennå</div>'}</div>`;
const gs=Object.entries(ST.g),mx=Math.max(1,...gs.map(e=>Math.abs(e[1].pr)));
$('#stage').innerHTML=`<div class="dg"><div class="kp wide"><h3>Saldo over tid · peker over grafen for detaljer</h3><div class="row seg" id="rg" style="max-width:260px;margin-bottom:10px">${[[25,"Siste 25"],[100,"Siste 100"],[0,"Alle"]].map(r=>`<button data-r="${r[0]}"${CR==r[0]?' class="on"':''}>${r[1]}</button>`).join('')}</div><canvas id="dc" style="height:300px"></canvas></div>`+
blk('Current record · siden reset',ST.cur)+blk('All-time record · beholdes ved reset',ST.all)+top('Topp 5 · denne runden',ST.cur)+top('Topp 5 · all time',ST.all)+
`<div class="kp wide"><h3>Profitt per spill · denne runden</h3>${gs.length?gs.map(([k,v])=>`<div class="gb"><span>${k}</span><i class="${v.pr>=0?'p':'n'}" style="width:${Math.abs(v.pr)/mx*100}%"></i><b class="${v.pr>=0?'w':'l'}">${sg(v.pr)}</b></div>`).join(''):'<div class="stats">Spill noen runder først</div>'}</div>
<button class="ghost" id="wipe">Slett all-time rekorder</button></div>`;
$$('#rg button').forEach(b=>b.onclick=()=>{CR=+b.dataset.r;$$('#rg button').forEach(y=>y.classList.toggle('on',y==b));chart()});chart();$('#wipe').onclick=function(){if(!this.dataset.s){this.dataset.s=1;this.textContent='Trykk igjen for å bekrefte';return}ST.all=fresh();ST.all.peak=Math.max(1000,bal);saveSt();dash()}}
const rnd=()=>Math.max(1,Math.min(1e6,Math.floor(99/(1-Math.random()))/100));
const num=id=>parseFloat($(id).value.replace(',','.'));

const PT={Lav:[10,3,1.6,1.4,1.1,1,.5,1,1.1,1.4,1.6,3,10],Middels:[33,11,4,2,1.1,.6,.3,.6,1.1,2,4,11,33],Høy:[170,24,8.1,2,.7,.2,.2,.2,.7,2,8.1,24,170]};
const RB=[['R','Rød 2×',2],['B','Svart 2×',2],['E','Partall 2×',2],['O','Oddersen 2×',2],['1','1–12 3×',3],['2','13–24 3×',3],['3','25–36 3×',3],['G','Grønn 0 36×',36]];
const RED=[1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36];
const ORD=[0,32,15,19,4,21,2,25,17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26],TAU=Math.PI*2,SG=TAU/37,rcol=v=>v==0?'#0a8f4f':RED.includes(v)?'#c1121f':'#14161f';
const SY=[['🍒',8],['🍋',6],['🔔',4],['💎',2],['7️⃣',1]].flatMap(([s,n])=>Array(n).fill(s)),SP={'🍒':4,'🍋':8,'🔔':20,'💎':60,'7️⃣':250};
const col=m=>m>=10?'#ff4d5e':m>=2?'#ff8a3d':m>=1?'#ffb703':'#9a8a45';
const mm=(m,k)=>{let p=.99;for(let i=0;i<k;i++)p*=(25-i)/(25-m-i);return p};

const T3L={14:'A',13:'K',12:'Q',11:'J',10:'T'},T3S={s:'♠',h:'♥',d:'♦',c:'♣'};
const T3N=['High card','Pair','Flush','Straight','Three of a kind','Straight flush'];
const t3h=c=>`<div class="pc${c[1]=='h'||c[1]=='d'?' red':''}"><b>${T3L[c[0]]||c[0]}</b><i>${T3S[c[1]]}</i></div>`;
function t3rank(c){let r=c.map(x=>x[0]).sort((a,b)=>b-a);const fl=c[0][1]==c[1][1]&&c[1][1]==c[2][1];const cnt={};r.forEach(v=>cnt[v]=(cnt[v]||0)+1);const ks=Object.keys(cnt).map(Number).sort((a,b)=>(cnt[b]-cnt[a])||(b-a));const pr=ks.map(k=>cnt[k]);const wheel=r[0]==14&&r[1]==3&&r[2]==2;const st=pr[0]==1&&(r[0]-r[2]==2||wheel);if(wheel)r=[3,2,1];
 if(st&&fl)return[5,r];if(pr[0]==3)return[4,ks];if(st)return[3,r];if(fl)return[2,r];if(pr[0]==2)return[1,ks];return[0,r]}
function t3cmp(a,b){if(a[0]!=b[0])return a[0]-b[0];for(let i=0;i<Math.max(a[1].length,b[1].length);i++){const d=(a[1][i]||0)-(b[1][i]||0);if(d)return d}return 0}
function t3view(rev){const hid=d=>d.map(()=>'<div class="pc back"></div>').join('');const dl=$('#t3dl'),pl=$('#t3pl');if(!dl||!pl)return;dl.innerHTML=S.d?(rev?S.d.map(t3h).join(''):hid(S.d)):'';pl.innerHTML=S.p?S.p.map(t3h).join(''):''}
function t3end(play){const a=S.a,pr=t3rank(S.p),dr=t3rank(S.d),q=dr[0]>=1||dr[1][0]>=12;const bonus=pr[0]==5?5:pr[0]==4?4:pr[0]==3?1:0;
 let anteRet=0,playRet=0,T=a;
 if(play){T=2*a;const c=t3cmp(pr,dr);if(!q){anteRet=2*a;playRet=a}else if(c>0){anteRet=2*a;playRet=2*a}else if(c==0){anteRet=a;playRet=a}}
 const R=anteRet+playRet+bonus*a;
 S.ph=0;$('#t3p').disabled=$('#t3f').disabled=true;$('#go').disabled=false;t3view(true);
 $('#t3s').textContent=`Du: ${T3N[pr[0]]} · Dealer: ${q?T3N[dr[0]]:'ikke kvalifisert'}${play?'':' · Fold'}`;
 done(T,R/T)}
const HN=['Thunder','Blaze','Midnight','Sunny','Ghost'],HP=[.4,.25,.15,.12,.08];
const hrow=(i,p)=>`<div class="hl-row"><span>${HN[i]} · ${(0.95/HP[i]).toFixed(2)}×</span><div class="hl-track"><i style="left:${p}%">🐎</i></div></div>`;
const FACE=['⚀','⚁','⚂','⚃','⚄','⚅'];
const TAU2=Math.PI*2;
const WHL=[{n:'Rød',c:'#e5383b',m:1.5,k:3},{n:'Blå',c:'#3a86ff',m:3,k:1},{n:'Grønn',c:'#2ecc71',m:1.5,k:2},{n:'Rosa',c:'#ff70c6',m:2,k:2},{n:'Gull',c:'#f5c518',m:9,k:1},{n:'Tapt',c:'#1b1f2e',m:0,k:15}];
const WSEG=(()=>{const a=[];WHL.forEach(w=>{for(let i=0;i<w.k;i++)a.push(w.n)});const o=new Array(24);let p=0;a.forEach(n=>{o[p]=n;p=(p+7)%24});return o})();
const WHM=n=>WHL.find(w=>w.n==n);
const WSG=TAU2/24;
function whDraw(rot){const c=$('#whc');if(!c)return;const d=Math.min(2,devicePixelRatio||1),W=320,x=c.getContext('2d');c.width=W*d;c.height=W*d;c.style.width=W+'px';c.style.height=W+'px';x.setTransform(d,0,0,d,0,0);
 const cx=W/2,R=W/2-6;x.clearRect(0,0,W,W);
 for(let i=0;i<24;i++){const n=WSEG[i],w=WHM(n),a0=rot+i*WSG,a1=a0+WSG;x.beginPath();x.moveTo(cx,cx);x.arc(cx,cx,R,a0,a1);x.closePath();x.fillStyle=w.c;x.fill();x.strokeStyle='rgba(255,255,255,.25)';x.lineWidth=1;x.stroke();
  x.save();x.translate(cx,cx);x.rotate(a0+WSG/2);x.fillStyle=n=='Tapt'?'rgba(255,255,255,.35)':'#fff';x.font=(n=='Gull'?'800 15px':'700 11px')+' system-ui,sans-serif';x.textAlign='right';x.textBaseline='middle';x.fillText(n=='Tapt'?'✕':w.m+'×',R-10,0);x.restore()}
 x.beginPath();x.arc(cx,cx,24,0,TAU2);x.fillStyle='#0b1020';x.fill();x.strokeStyle='#ffe27a';x.lineWidth=3;x.stroke();
 x.fillStyle='#ffe27a';x.font='800 12px system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('FK',cx,cx);
}
function whSpin(t,cb){const c0=S.rot||0,base=-Math.PI/2-(t+.5)*WSG,end=base+Math.ceil((c0+TAU2*5-base)/TAU2)*TAU2,t0=performance.now(),D=4200;
 const f=now=>{const p=Math.min(1,(now-t0)/D),e=1-Math.pow(1-p,3),r=c0+(end-c0)*e;S.rot=r;whDraw(r);if(p<1)S.raf=requestAnimationFrame(f);else cb()};
 S.raf=requestAnimationFrame(f)}
const DSM=s=>0.95*36/(6-Math.abs(s-7));
const SCS=[{s:'💎',m:50,p:.0012},{s:'7️⃣',m:20,p:.0045},{s:'🍀',m:10,p:.02},{s:'⭐',m:5,p:.04},{s:'🍒',m:2,p:.1},{s:'🍋',m:1.5,p:.12}];
const SCRTP=()=>(SCS.reduce((a,t)=>a+t.p*t.m,0)*100).toFixed(0);
function scRoll(){let r=Math.random();for(const t of SCS){if(r<t.p)return t;r-=t.p}return null}
function scGrid(t){const cells=new Array(9).fill(null),cnt={};
 if(t){const pos=[];while(pos.length<3){const i=Math.random()*9|0;if(!pos.includes(i))pos.push(i)}pos.forEach(i=>cells[i]=t.s);cnt[t.s]=3}
 for(let i=0;i<9;i++){if(cells[i])continue;const pool=SCS.map(x=>x.s).filter(s=>(cnt[s]||0)<2&&s!==(t&&t.s));const s=pool[Math.random()*pool.length|0];cells[i]=s;cnt[s]=(cnt[s]||0)+1}
 return cells}
function scEnd(){if(!S.on)return;S.on=0;S.cov.forEach(c=>c.classList.add('off'));const kids=$('#scg').children;S.cells.forEach((s,i)=>{if(S.t&&s==S.t.s)kids[i].classList.add('hit')});
 $('#sch').textContent=S.t?`Tre ${S.t.s} · ${S.t.m}× gevinst!`:'Ingen gevinst denne gangen';$('#go').textContent='Kjøp skrapelodd';done(S.b,S.t?S.t.m:0)}
const FBN={h:'Nordvik FK',b:'Sørbyen IL'};
function fbSim(){const ev=[];for(let m=1;m<=90;m++){const o=Math.random()<.5?['h','b']:['b','h'];o.forEach(sd=>{const lam=sd=='h'?1.45:1.15;if(Math.random()<lam/90)ev.push([m,sd])})}
 let hg=0,ag=0;ev.forEach(e=>e[1]=='h'?hg++:ag++);const f=ev.length?ev[0][1]:'-';const w=hg>ag?'1':hg==ag?'X':'2';return{ev,f,w,hg,ag}}
let FBP=null;
function fbProbs(){if(!FBP){const N=40000,c={};for(let i=0;i<N;i++){const r=fbSim(),k=r.f+r.w;c[k]=(c[k]||0)+1}FBP={};for(const k in c)FBP[k]=c[k]/N}return FBP}
const fbM=(f,w)=>0.95/(fbProbs()[f+w]||1e-4);
const AVS=['🎩','🦊','🐺','🦁','🐸','🐯','👑','🤠','🦄','🐉','🎲','♠️','💎','🚀','🌟','🍀','🐔','🎰','⚽','🏆','🧙','🦈','🐙','🦉'];
const AVI=()=>{try{return localStorage.getItem('fs_av')||'🎩'}catch(e){return '🎩'}};
const pTitle=n=>n>=200?'Kasinolegende':n>=50?'Høyrulleren':n>=10?'Stamgjest':'Nybegynner';
async function renameTo(n){if(!n||n==NAME){NMSG='';return}clearTimeout(PU);
 if(NET===1){try{await api('/api/score',{method:'POST',headers:JH,body:sc({name:n,old:NAME,evs:EVQ.splice(0)})})}catch(x){NMSG='Kunne ikke bytte til «'+n+'» – navnet er opptatt eller serveren svarer ikke.';return}}
 NAME=n;NMSG='';try{localStorage.setItem('fs_name',NAME)}catch(x){}await pull()}


let ADM={pw:'',data:null,tab:'over',q:'',msg:''};
const ADM_TABS=[['over','Oversikt'],['play','Spillere'],['feed','Liveflyt'],['ban','Utestengt']];
async function admPost(body){const r=await fetch('/api/admin',{method:'POST',headers:JH,body:JSON.stringify(Object.assign({pw:ADM.pw},body))});let j={};try{j=await r.json()}catch(e){}return{ok:r.ok,j}}
async function admLoad(){const r=await admPost({action:'overview'});if(!r.ok){ADM={pw:'',data:null,tab:'over',q:'',msg:r.j.err||'Noe gikk galt'};return admRender()}ADM.data=r.j;admRender()}
async function admLogin(){ADM.pw=($('#admpw')||{value:''}).value;ADM.msg='';await admLoad()}
async function admAct(body,ok){const r=await admPost(body);ADM.msg=r.ok?ok:(r.j.err||'Kunne ikke utføre');await pull();await admLoad()}
function admRender(){const el=$('#adm');if(!el)return;
 if(!ADM.data){el.innerHTML=`<div class="kp"><h3>Admin</h3><label>Passord</label><input type="password" id="admpw"><div style="margin-top:10px"><button class="go" id="admgo">Logg inn</button></div><div class="l" style="margin-top:8px">${esc(ADM.msg)}</div></div>`;
  $('#admgo').onclick=admLogin;$('#admpw').onkeydown=e=>{if(e.key=='Enter')admLogin()};return}
 const D=ADM.data,S=D.stats;
 let body='';
 if(ADM.tab=='over'){
  body=`<div class="adm-stats">${[['Spillere',S.players],['Online nå',S.online],['Utestengt',S.banned],['Turnering #',S.tid],['Poker',S.pk=='lobby'?'Lobby':S.pk=='playing'?'Spiller':'Ferdig'],['Ved bordet',S.pkn]].map(r=>`<div class="adm-stat"><small>${r[0].toUpperCase()}</small><b>${r[1]}</b></div>`).join('')}</div>
  <h4 class="adm-h">Topp 5 · høyeste saldo</h4>${D.players.slice().sort((a,b)=>b.peak-a.peak).slice(0,5).map((p,i)=>`<div class="kr"><span>${i+1}. ${TTL(p.name)}${esc(p.name)}</span><b>${fmt(p.peak)} kr</b></div>`).join('')||'<div class="stats">Ingen spillere ennå</div>'}`;
 }else if(ADM.tab=='play'){
  const q=ADM.q.toLowerCase(),list=D.players.filter(p=>!q||p.name.toLowerCase().includes(q));
  body=`<input type="text" id="admq" placeholder="Søk etter navn" value="${esc(ADM.q)}" style="margin-bottom:10px">
  ${list.map(p=>`<div class="adm-row"><div class="adm-who"><b>${p.online?'<span class="adm-dot"></span>':''}${esc(p.name)}${p.banned?' <em>(utestengt)</em>':''}</b><small>${p.pk?'♠ ved bordet · ':''}rekord ${fmt(p.peak)} kr · ${p.mult?p.mult.toFixed(2)+'×':'–'} · størst +${fmt(p.win)} kr</small></div>
  <input type="text" maxlength="20" data-n="${esc(p.name)}" value="${esc(p.title)}" placeholder="Tittel">
  <div class="adm-btns"><input type="number" min="1" max="10000000" step="1" data-amt="${esc(p.name)}" placeholder="kr" style="max-width:120px"><button class="ghost" data-act="grant" data-name="${esc(p.name)}">Gi kr</button><button class="ghost" data-act="title" data-name="${esc(p.name)}">Lagre tittel</button><button class="ghost" data-act="reset" data-name="${esc(p.name)}">Nullstill rekord</button><button class="ghost" data-act="${p.banned?'unban':'ban'}" data-name="${esc(p.name)}">${p.banned?'Opphev utestengelse':'Utesteng'}</button><button class="ghost adm-del" data-act="delete" data-name="${esc(p.name)}">Slett</button></div></div>`).join('')||'<div class="stats">Ingen treff</div>'}`;
 }else if(ADM.tab=='feed'){
  body=`<div class="row" style="margin-bottom:10px"><button class="ghost adm-del" id="admclr">Tøm liveflyt</button></div>${D.feed.map(f=>`<div class="kr"><span>${+f.n>0?'🟢':'🔴'} ${esc(f.name)} · ${esc(f.g)} · ${(+f.m).toFixed(2)}×</span><b class="${+f.n>0?'w':'l'}">${+f.n>0?'+':'−'}${fmt(Math.abs(+f.n))} kr</b></div>`).join('')||'<div class="stats">Ingen runder ennå</div>'}`;
 }else{
  body=D.banned.map(b=>`<div class="kr"><span>${esc(b.name)}</span><button class="ghost" data-act="unban" data-name="${esc(b.name)}">Opphev</button></div>`).join('')||'<div class="stats">Ingen utestengte spillere</div>';
 }
 el.innerHTML=`<div class="kp"><div class="adm-top"><h3>Admin</h3><div class="adm-tabs">${ADM_TABS.map(t=>`<button class="ghost${ADM.tab==t[0]?' on':''}" data-tab="${t[0]}">${t[1]}</button>`).join('')}</div><div class="row"><button class="ghost" id="admref">Oppdater</button><button class="ghost" id="admout">Logg ut</button></div></div>
 <div class="adm-body">${body}${ADM.tab=='over'?'<div style="margin-top:18px"><button class="ghost adm-del" id="admwipe">Nullstill alt · rekorder, penger, navn og liveflyt</button></div>':''}</div><div class="l" style="margin-top:10px">${esc(ADM.msg)}</div></div>`;
 $$('[data-tab]').forEach(b=>b.onclick=()=>{ADM.tab=b.dataset.tab;ADM.msg='';admRender()});
 $('#admref').onclick=()=>{ADM.msg='';admLoad()};
 $('#admout').onclick=()=>{ADM={pw:'',data:null,tab:'over',q:'',msg:''};admRender()};
 const q=$('#admq');if(q)q.onchange=()=>{ADM.q=q.value;admRender()};
 const wp=$('#admwipe');if(wp)wp.onclick=()=>{if(!ADM.arm){ADM.arm=1;wp.textContent='Trykk igjen for å nullstille ALT';setTimeout(()=>{ADM.arm=0;if(wp.isConnected)wp.textContent='Nullstill alt · rekorder, penger, navn og liveflyt'},5000);return}ADM.arm=0;admAct({action:'wipe'},'Alt er nullstilt – alle penger er tilbake på startsaldo')};
 const clr=$('#admclr');if(clr)clr.onclick=()=>admAct({action:'clearfeed'},'Liveflyt tømt');
 $$('[data-act]').forEach(b=>b.onclick=()=>{const n=b.dataset.name,a=b.dataset.act;
  if(a=='delete'&&!confirm('Slette '+n+' helt? Rekordene fjernes og navnet blir ledig.'))return;
  if(a=='grant'){let v='';$$('[data-amt]').forEach(i=>{if(i.dataset.amt==n)v=i.value});return admAct({action:'grant',name:n,amount:v},'Ga '+v+' kr til '+n)}
  if(a=='title'){let v='';$$('[data-n]').forEach(i=>{if(i.dataset.n==n)v=i.value});return admAct({action:'title',name:n,title:v},'Tittel lagret for '+n)}
  const ok={ban:'Utestengt '+n,unban:'Utestengelse opphevet for '+n,reset:'Rekord nullstilt for '+n,delete:'Slettet '+n}[a];
  admAct({action:a,name:n},ok)});
}
const PF={n:'Profil',v:1,go:'',ctrl:'',stage:'',init(){pfr()},act(){},lock:()=>0};
function pfr(){
 try{if(!localStorage.getItem('fs_since'))localStorage.setItem('fs_since',new Date().toLocaleDateString('nb-NO'))}catch(e){}
 const A=ST.all,since=(()=>{try{return localStorage.getItem('fs_since')||'–'}catch(e){return '–'}})(),av=AVI();
 const fav=Object.entries(ST.g).sort((a,b)=>b[1].n-a[1].n)[0];
 const flag=k=>{try{return localStorage.getItem(k)!==null}catch(e){return false}};
 const B=[['Første gevinst',A.w>=1],['10× multiplikator',A.mult>=10],['100 runder',A.n>=100],['Prøvd alle spill',Object.keys(ST.g).length>=games.length],['Høyrulleren · 10 000 kr',A.peak>=10000],['Turneringsspiller',flag('fs_pk_tid')],['Gull på hjulet',flag('fs_gold')]];
 const stats=[['Runder spilt',A.n],['Seiersrate',A.n?(A.w/A.n*100).toFixed(1)+' %':'–'],['Største gevinst',A.win?'+'+fmt(A.win)+' kr':'–'],['Høyeste multiplikator',A.mult?A.mult.toFixed(2)+'×':'–'],['Totalt innsatt',fmt(A.wag)+' kr'],['Profitt',(A.pr>=0?'+':'−')+fmt(Math.abs(A.pr))+' kr'],['Favorittspill',fav?fav[0]:'–'],['Høyeste saldo',fmt(A.peak)+' kr']];
 $('#stage').innerHTML=`<div class="pf">
  <div class="pf-hero"><div class="pf-av">${av}</div><div class="pf-who"><div class="pf-title">${pTitle(A.n)}</div><div class="pf-name">${esc(NAME)}</div><div class="stats" style="margin:4px 0 0">Spiller siden ${esc(since)} · saldo ${fmt(bal)} kr</div></div></div>
  <div class="kp"><h3>Innstillinger</h3><label>Visningsnavn</label><input type="text" id="pfn" maxlength="20" value="${esc(NAME)}"><div class="l" style="margin:8px 0;font-weight:700">${esc(NMSG)}</div><label>Avatar</label><div class="pf-av-grid">${AVS.map(a=>`<button data-a="${a}" class="${a==av?'on':''}">${a}</button>`).join('')}</div></div>
  <div class="pf-stats">${stats.map(r=>`<div class="pf-stat"><small>${r[0].toUpperCase()}</small><b>${r[1]}</b></div>`).join('')}</div>
  <div class="kp"><h3>Merker</h3><div class="pf-badges">${B.map(b=>`<span class="pf-badge${b[1]?' on':''}">${b[1]?'🏅':'🔒'} ${b[0]}</span>`).join('')}</div></div><div id="adm"></div></div>`;
 $$('.pf-av-grid button').forEach(b=>b.onclick=()=>{try{localStorage.setItem('fs_av',b.dataset.a)}catch(e){}pfr()});
 $('#pfn').onchange=async e=>{await renameTo(cl(e.target.value));pfr()};
 admRender();
}

const GCOL=["#16305e,#0a1a33","#5c0d14,#2a0508","#2b2b2b,#0d0d0d","#0f4d2b,#06241a","#1a1a4d,#0b0b26","#6b4f10,#2e2105","#4a0f2a,#1f0512","#0f5a2e,#052a15","#5c1010,#250606","#4d2e0a,#1f1204","#0b3d24,#041a10","#3e2410,#1a0e05","#2e2e2e,#121212","#0c2a52,#04122a","#5a0c3a,#25041a","#1f0f4a,#0b0524","#0d4a22,#042010","#6b5010,#2c2006","#3b0a4a,#14051f","#5a1a00,#200800","#0b4a2a,#031a0e"];
const PUMPQ=i=>Math.min(.6,.03+.025*i);
const PUMPM=k=>{let s=1;for(let i=0;i<k;i++)s*=1-PUMPQ(i);return .97/s};
const DT_DIFF={lett:{n:3,t:1,l:'Lett · 1 av 3 er drage'},middels:{n:3,t:2,l:'Middels · 2 av 3 er drager'},umulig:{n:4,t:2,l:'Umulig · 2 av 4 er drager'}};
const DT_M=(L,n,t)=>{let s=1;for(let i=0;i<L;i++)s*=(n-t)/n;return .97/s};
const BJS=['♠','♥','♦','♣'],BJR=['','A','2','3','4','5','6','7','8','9','10','J','Q','K'];
const bjDraw=()=>({r:1+Math.random()*13|0,s:Math.random()*4|0});
const bjv=c=>c.r==1?11:c.r>=10?10:c.r;
function bjT(h){let t=0,a=0;h.forEach(c=>{t+=bjv(c);if(c.r==1)a++});while(t>21&&a>0){t-=10;a--}return t}
function bjCard(c,hid){if(hid)return '<div class="bj-card bj-back"></div>';const red=c.s==1||c.s==2;return `<div class="bj-card${red?' red':''}"><b>${BJR[c.r]}</b><i>${BJS[c.s]}</i></div>`}
function pmView(){const k=S.k,m=k?PUMPM(k):1,el=$('#pmb');if(!el)return;
 el.style.transform=`scale(${Math.min(2.2,.55+.07*k).toFixed(3)})`;el.style.filter=`hue-rotate(${-k*9}deg) saturate(${(1+k*.04).toFixed(2)})`;
 const v=$('#pmv');v.textContent=m.toFixed(2)+'×';v.style.color=k>=6?'#e0303f':k>=3?'#ffd23f':'#3fd47a';
 $('#pmbar').style.width=Math.min(100,k*8)+'%';
 const c=$('#pmc');c.disabled=!(S.on&&k>0);c.textContent=k?`Ta ut ${(S.b*PUMPM(k)).toFixed(2)} kr`:'Ta ut gevinst'}
function pmPump(){if(!S.on)return;
 if(Math.random()<PUMPQ(S.k)){S.on=0;$('#pmb').classList.add('pm-pop');$('#pmx').textContent='💥 SPRENG';$('#pmv').textContent='0.00×';$('#pmv').style.color='#e0303f';$('#pmc').disabled=true;done(S.b,0);return}
 S.k++;pmView()}
function pmCash(){if(!S.on||!S.k)return;S.on=0;const m=PUMPM(S.k);pmView();done(S.b,m)}
function dtUnlock(){$$('#dtd button').forEach(x=>x.disabled=false)}
function dtRender(){const el=$('#dtw');if(!el)return;const cfg=DT_DIFF[S.d];let h='';
 for(let r=7;r>=0;r--){const cur=S.on&&r==S.lvl,past=r<S.lvl;
  h+=`<div class="dt-row${cur?' cur':''}${past?' done':''}" style="grid-template-columns:74px repeat(${cfg.n},1fr)"><span class="dt-m">${DT_M(r+1,cfg.n,cfg.t).toFixed(2)}×</span>`;
  for(let j=0;j<cfg.n;j++){const trap=S.rows[r]&&S.rows[r].has(j);let cls='dt-t',sym='';
   if(past){if(S.picked[r]===j){cls+=' ok';sym='🥚'}else cls+=' dim'}
   else if(S.dead&&S.dead.r==r&&S.dead.j==j){cls+=' bad';sym='🐉'}
   else if(cur){cls+=' ac'}
   else cls+=' off';
   h+=`<button class="${cls}" data-r="${r}" data-j="${j}"${cur?'':' disabled'}>${sym}</button>`}
  h+='</div>'}
 el.innerHTML=h;el.querySelectorAll('.dt-t.ac').forEach(b=>b.onclick=()=>dtPick(+b.dataset.r,+b.dataset.j));
 const c=$('#dtc');if(c){c.disabled=!(S.on&&S.lvl>0);c.textContent=S.lvl?`Ta ut ${(S.b*DT_M(S.lvl,cfg.n,cfg.t)).toFixed(2)} kr`:'Ta ut gevinst'}}
function dtPick(r,j){if(!S.on||r!=S.lvl)return;const cfg=DT_DIFF[S.d];
 if(S.rows[r].has(j)){S.on=0;S.ended=1;S.dead={r,j};dtUnlock();dtRender();$('#dti').textContent='Dragen tok deg – innsatsen er tapt';return done(S.b,0)}
 S.picked[r]=j;S.lvl++;
 if(S.lvl>=8){S.on=0;S.ended=1;dtUnlock();dtRender();$('#dti').textContent='Toppen nådd!';return done(S.b,DT_M(8,cfg.n,cfg.t))}
 $('#dti').textContent=`Trygt. Neste rad: ${DT_M(S.lvl+1,cfg.n,cfg.t).toFixed(2)}× – eller ta ut nå`;dtRender()}
function dtCash(){if(!S.on||!S.lvl)return;const cfg=DT_DIFF[S.d],m=DT_M(S.lvl,cfg.n,cfg.t);S.on=0;S.ended=1;dtUnlock();dtRender();$('#dti').textContent='Du tok ut – bra valg';done(S.b,m)}
function bjRender(){const hid=S.st=='play';
 $('#bjdh').innerHTML=S.d.map((c,i)=>bjCard(c,hid&&i==1)).join('');
 $('#bjph').innerHTML=S.p.map(c=>bjCard(c,false)).join('');
 $('#bjdt').textContent=!S.d.length?'':hid?'?':bjT(S.d);
 $('#bjpt').textContent=S.p.length?bjT(S.p):'';
 $('#bjh').disabled=!hid;$('#bjs').disabled=!hid;$('#bjd').disabled=!(hid&&S.p.length==2)}
function bjHit(){if(S.st!='play')return;S.p.push(bjDraw());const t=bjT(S.p);if(t>21)return bjEnd(0,'Over 21 – du tapte');if(t==21)return bjStand();bjRender()}
function bjStand(){if(S.st!='play')return;S.st='dealer';while(bjT(S.d)<17)S.d.push(bjDraw());
 const p=bjT(S.p),d=bjT(S.d);
 if(d>21)return bjEnd(2,'Dealer sprakk – du vinner');
 if(p>d)return bjEnd(2,'Du vinner');if(p==d)return bjEnd(1,'Uavgjort – innsatsen tilbake');return bjEnd(0,'Dealer vinner')}
function bjDouble(){if(S.st!='play'||S.p.length!=2)return;const b2=take();if(!b2)return;S.bet+=b2;S.p.push(bjDraw());
 if(bjT(S.p)>21)return bjEnd(0,'Over 21 – du tapte');return bjStand()}
function bjEnd(m,txt){S.on=0;S.st='end';const r=$('#bjr');r.textContent=txt;r.className='bj-res '+(m>1?'w':m==1?'':'l');$('#go').disabled=false;bjRender();done(S.bet,m)}

const games=[
{n:'Dice',i:'🎲',go:'Kast terning',
ctrl:`<label>Vinnersjanse: <span id="ch">50</span> %</label><input type="range" id="cs" min="2" max="98" value="50"><label>Retning</label><div class="row seg" id="sg"><button class="on" data-m="u">Under</button><button data-m="o">Over</button></div><div class="stats" id="di"></div>`,
stage:`<div class="big" id="dn">50.00</div><div class="bar" id="db"><i></i><u></u></div>`,
init(){S={m:'u'};const u=()=>{S.ch=+$('#cs').value;$('#ch').textContent=S.ch;const i=$('#db i');i.style.left=S.m=='u'?0:(100-S.ch)+'%';i.style.width=S.ch+'%';$('#di').textContent=`Multiplikator ${(99/S.ch).toFixed(4)}× · ${S.m=='u'?'Rull under '+S.ch.toFixed(2):'Rull over '+(100-S.ch).toFixed(2)}`};
$('#cs').oninput=u;$$('#sg button').forEach(b=>b.onclick=()=>{S.m=b.dataset.m;$$('#sg button').forEach(x=>x.classList.toggle('on',x==b));u()});u()},
act(){const b=take();if(!b)return;const r=Math.floor(Math.random()*10000)/100,w=S.m=='u'?r<S.ch:r>100-S.ch;$('#db u').style.left=`calc(${r}% - 2px)`;const n=$('#dn');n.textContent=r.toFixed(2);n.style.color=C(w?'--g':'--r');done(b,w?99/S.ch:0)},lock:()=>0},

{n:'Limbo',i:'🚀',go:'Spill',
ctrl:`<label>Mål-multiplikator</label><input type="text" id="lt" value="2.00"><div class="stats" id="li"></div>`,
stage:`<div class="big" id="ln">1.00×</div>`,
init(){S={};const u=()=>{const t=num('#lt');$('#li').textContent=t>=1.01&&t<=1e6?`Vinnersjanse: ${(99/t).toFixed(4)} %`:'Velg et mål mellom 1.01 og 1 000 000'};$('#lt').oninput=u;u()},
act(){if(S.busy)return;const t=num('#lt');if(!(t>=1.01&&t<=1e6))return msg('Målet må være mellom 1.01 og 1 000 000','l');const b=take();if(!b)return;
const r=rnd(),t0=performance.now(),n=$('#ln');S.busy=1;$('#go').disabled=true;n.style.color=C('--t');
const f=()=>{const p=Math.min(1,(performance.now()-t0)/700);n.textContent=(1+(r-1)*(1-(1-p)**3)).toFixed(2)+'×';
if(p<1)return requestAnimationFrame(f);const w=r>=t;n.style.color=C(w?'--g':'--r');S.busy=0;$('#go').disabled=false;done(b,w?t:0)};f()},lock:()=>S.busy},

{n:'Mines',i:'💣',go:'Start spill',
ctrl:`<label>Miner: <span id="mc">3</span></label><input type="range" id="ms" min="1" max="24" value="3"><div class="stats" id="mi">Flere miner gir høyere multiplikator.</div>`,
stage:`<div class="grid" id="g"></div>`,
init(){S={on:0};$('#ms').oninput=()=>$('#mc').textContent=$('#ms').value;
$('#g').innerHTML=Array.from({length:25},(_,i)=>`<button class="tile" disabled data-i="${i}"></button>`).join('');
$('#g').onclick=e=>{const el=e.target.closest('.tile');if(el&&S.on)S.pick(el)};
const info=()=>{$('#go').textContent=S.k?`Ta ut ${fmt(S.b*mm(S.m,S.k))} kr`:'Åpne en rute';$('#mi').textContent=S.k<25-S.m?`Nå ${mm(S.m,S.k).toFixed(2)}× · Neste ${mm(S.m,S.k+1).toFixed(2)}×`:''};
const end=m=>{S.on=0;$$('.tile').forEach((t,i)=>{t.disabled=true;if(S.mines.has(i)&&!t.textContent){t.textContent='💣';t.style.opacity=.5}});$('#ms').disabled=false;$('#go').textContent='Start spill';done(S.b,m)};
S.pick=el=>{const i=+el.dataset.i;if(S.mines.has(i)){el.className='tile x';el.textContent='💣';end(0)}else{el.className='tile s';el.textContent='💎';el.disabled=true;S.k++;if(S.k==25-S.m)end(mm(S.m,S.k));else info()}};
S.cash=()=>end(mm(S.m,S.k));S.info=info},
act(){if(!S.on){const b=take();if(!b)return;S.b=b;S.m=+$('#ms').value;S.k=0;S.mines=new Set();while(S.mines.size<S.m)S.mines.add(Math.random()*25|0);S.on=1;$('#ms').disabled=true;$$('.tile').forEach(t=>{t.disabled=false;t.className='tile';t.textContent='';t.style.opacity=1});msg('');S.info()}else if(S.k>0)S.cash()},lock:()=>S.on},

{n:'Crash',i:'📈',go:'Plasser innsats',
ctrl:`<label>Auto ta ut ved (valgfritt)</label><input type="text" id="ca" placeholder="f.eks. 2.00"><div class="stats">Ta ut før kurven krasjer.</div>`,
stage:`<canvas id="cv" width="640" height="400"></canvas>`,
init(){S={st:0};const x=$('#cv').getContext('2d'),W=640,H=400;
S.draw=(m,cr)=>{x.clearRect(0,0,W,H);x.strokeStyle=C('--b');x.lineWidth=1;for(let i=1;i<5;i++){x.beginPath();x.moveTo(0,i*80);x.lineTo(W,i*80);x.stroke()}
const ts=Math.log(m)/.2,xm=Math.max(6,ts*1.15),ym=Math.max(2,m*1.25),P=s=>[30+s/xm*(W-60),H-30-(Math.exp(.2*s)-1)/(ym-1)*(H-60)];
x.beginPath();x.lineWidth=5;x.lineCap='round';x.strokeStyle=C(cr?'--r':'--g');x.moveTo(...P(0));for(let s=0;s<ts;s+=Math.max(ts/60,.01))x.lineTo(...P(s));x.lineTo(...P(ts));x.stroke();
x.fillStyle=C(cr?'--r':'--t');x.textAlign='center';x.font='800 64px system-ui,sans-serif';x.fillText(m.toFixed(2)+'×',W/2,H/2);if(cr){x.font='700 20px system-ui,sans-serif';x.fillText('Krasjet!',W/2,H/2+34)}};
S.draw(1,0);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){const g=$('#go');
if(S.st==0){const b=take();if(!b)return;S.b=b;S.c=rnd();S.a=num('#ca')||0;S.cashed=0;S.t0=performance.now();S.st=1;g.textContent='Ta ut';msg('');
const loop=()=>{const m=Math.exp(.2*(performance.now()-S.t0)/1000);
if(!S.cashed&&S.a>=1.01&&S.a<=S.c&&m>=S.a){S.cashed=S.a;done(S.b,S.a);g.disabled=true;g.textContent='Venter…'}
if(m>=S.c){S.st=0;S.draw(S.c,1);if(!S.cashed)done(S.b,0);g.disabled=false;g.textContent='Plasser innsats';return}
S.draw(m,0);S.raf=requestAnimationFrame(loop)};loop()}
else if(!S.cashed){const m=Math.max(1,Math.floor(Math.exp(.2*(performance.now()-S.t0)/1000)*100)/100);if(m>=S.c)return;S.cashed=m;done(S.b,m);g.disabled=true;g.textContent='Venter…'}},lock:()=>S.st&&!S.cashed},

{n:'Plinko',i:'🔻',go:'Slipp ball',
ctrl:`<label>Risiko</label><div class="row seg" id="sg"><button class="on" data-r="Lav">Lav</button><button data-r="Middels">Middels</button><button data-r="Høy">Høy</button></div><div class="stats">Du kan slippe flere baller samtidig. Høy risiko gir store gevinster, men oftere tap.</div>`,
stage:`<canvas id="cv" width="600" height="500"></canvas>`,
init(){S={r:'Lav',balls:[],until:0,raf:0};const x=$('#cv').getContext('2d');
const draw=now=>{x.clearRect(0,0,600,500);x.fillStyle=C('--m');for(let r=0;r<12;r++)for(let j=0;j<r+3;j++){x.beginPath();x.arc(300+(j-(r+2)/2)*40,40+r*34,4,0,7);x.fill()}
x.font='700 11px system-ui,sans-serif';x.textAlign='center';PT[S.r].forEach((m,k)=>{const px=300+(k-6)*40,up=S.fl&&S.fl[k]>now?6:0;x.fillStyle=col(m);x.fillRect(px-18,448-up,36,26);x.fillStyle='#04210a';x.fillText(m,px,465-up)});
S.balls=S.balls.filter(b=>{const p=(now-b.t0)/110;if(p>=12){done(b.b,b.T[b.k]);S.fl=S.fl||{};S.fl[b.k]=now+300;S.until=now+320;return false}
const r=Math.floor(p),f=p-r,y=q=>40+q*34-12,X=b.xs[r]+(b.xs[r+1]-b.xs[r])*f,Y=y(r)+(y(r+1)-y(r))*f-Math.sin(Math.PI*f)*12;
x.fillStyle='#ffd23f';x.beginPath();x.arc(X,Y,7,0,7);x.fill();return true})};
const loop=t=>{draw(t);S.raf=S.balls.length||t<S.until?requestAnimationFrame(loop):0};S.go=()=>{if(!S.raf)S.raf=requestAnimationFrame(loop)};S.draw=draw;
$$('#sg button').forEach(b=>b.onclick=()=>{S.r=b.dataset.r;$$('#sg button').forEach(y=>y.classList.toggle('on',y==b));draw(performance.now())});
draw(0);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){const b=take();if(!b)return;let k=0;const xs=[300];for(let r=0;r<12;r++){k+=Math.random()<.5;xs.push(300+(2*k-(r+1))*20)}
S.balls.push({b,k,xs,T:PT[S.r],t0:performance.now()});S.go()},lock:()=>S.balls.length},

{n:'Coinflip',i:'🪙',go:'Kast mynt',
ctrl:`<label>Velg side</label><div class="row seg" id="sg"><button class="on" data-s="K">Krone</button><button data-s="M">Mynt</button></div><div class="stats">Utbetaling 1.98×</div>`,
stage:`<div class="coin" id="coin">K</div>`,
init(){S={s:'K'};$$('#sg button').forEach(b=>b.onclick=()=>{S.s=b.dataset.s;$$('#sg button').forEach(x=>x.classList.toggle('on',x==b))})},
act(){if(S.busy)return;const b=take();if(!b)return;const r=Math.random()<.5?'K':'M',c=$('#coin');S.busy=1;$('#go').disabled=true;c.textContent='?';c.style.transition='transform .85s ease-out';c.style.transform='rotateY(1440deg)';
setTimeout(()=>{c.style.transition='none';c.style.transform='rotateY(0)';c.textContent=r;S.busy=0;$('#go').disabled=false;done(b,r==S.s?1.98:0)},900)},lock:()=>S.busy},

{n:'Hi-Lo',i:'🃏',go:'Start spill',
ctrl:`<div class="stats">Gjett om neste kort er høyere eller lavere. Lik verdi teller som seier. Ta ut når du vil.</div>`,
stage:`<div class="card" id="cd">?</div><div class="row" style="width:100%;max-width:360px"><button class="ghost" id="hi" disabled>Høyere</button><button class="ghost" id="lo" disabled>Lavere</button></div>`,
init(){S={on:0};const N=['A','2','3','4','5','6','7','8','9','10','J','Q','K'],su=['♠','♥','♦','♣'];
const show=i=>{const s=su[Math.random()*4|0],c=$('#cd');c.textContent=N[i]+s;c.className='card'+(s=='♥'||s=='♦'?' r':'')};
const upd=()=>{$('#hi').textContent=`Høyere · ${(.99*13/(13-S.i)).toFixed(2)}×`;$('#lo').textContent=`Lavere · ${(.99*13/(S.i+1)).toFixed(2)}×`;$('#go').textContent=S.m>1?`Ta ut ${fmt(S.b*S.m)} kr`:'Gjett…'};
const stop=()=>{S.on=0;$('#hi').disabled=$('#lo').disabled=true;$('#go').textContent='Start spill'};
S.start=b=>{S.b=b;S.m=1;S.i=Math.random()*13|0;S.on=1;show(S.i);$('#hi').disabled=$('#lo').disabled=false;msg('');upd()};
S.cash=()=>{stop();done(S.b,S.m)};
const g=up=>{const n=Math.random()*13|0,p=up?(13-S.i)/13:(S.i+1)/13,w=up?n>=S.i:n<=S.i;show(n);if(w){S.m*=.99/p;S.i=n;upd()}else{stop();done(S.b,0)}};
$('#hi').onclick=()=>S.on&&g(1);$('#lo').onclick=()=>S.on&&g(0)},
act(){if(!S.on){const b=take();if(b)S.start(b)}else if(S.m>1)S.cash()},lock:()=>S.on},

{n:'Roulette',i:'🎡',go:'Spinn',
ctrl:`<label>Spill på</label><div class="row seg wrap" id="sg">`+RB.map((b,i)=>`<button${i?'':' class="on"'} data-k="${b[0]}">${b[1]}</button>`).join('')+`</div><div class="stats">Europeisk roulette, 2.7 % husfordel.</div>`,
stage:`<canvas id="rc" width="560" height="560"></canvas><div class="rh" id="rh"></div><div class="rr G" id="rn">0</div>`,
init(){S={k:'R',wa:0,ba:0,br:187,w:-1,h:[]};const x=$('#rc').getContext('2d'),cx=280,cy=280,r0=160,r1=214;
$$('#sg button').forEach(b=>b.onclick=()=>{S.k=b.dataset.k;$$('#sg button').forEach(y=>y.classList.toggle('on',y==b))});
S.draw=()=>{x.clearRect(0,0,560,560);let g=x.createRadialGradient(cx,cy,225,cx,cy,278);g.addColorStop(0,'#6b4422');g.addColorStop(.55,'#8a5a2b');g.addColorStop(1,'#2b1a0a');x.fillStyle=g;x.beginPath();x.arc(cx,cy,278,0,TAU);x.fill();
x.strokeStyle='#d4af37';x.lineWidth=3;x.beginPath();x.arc(cx,cy,274,0,TAU);x.stroke();
g=x.createRadialGradient(cx,cy,205,cx,cy,254);g.addColorStop(0,'#1b1209');g.addColorStop(.7,'#3a2714');g.addColorStop(1,'#120c06');x.fillStyle=g;x.beginPath();x.arc(cx,cy,254,0,TAU);x.fill();
x.font='700 15px system-ui,sans-serif';x.textAlign='center';x.textBaseline='alphabetic';
for(let i=0;i<37;i++){const n=ORD[i],a0=S.wa+i*SG-Math.PI/2,a1=a0+SG;x.beginPath();x.arc(cx,cy,r1,a0,a1);x.arc(cx,cy,r0,a1,a0,true);x.closePath();x.fillStyle=rcol(n);x.fill();x.strokeStyle='#d4af37';x.lineWidth=1.2;x.stroke();
x.save();x.translate(cx,cy);x.rotate(S.wa+(i+.5)*SG);x.fillStyle='#fff';x.fillText(n,0,-(r1-21));x.restore()}
if(S.w>=0){const a0=S.wa+S.w*SG-Math.PI/2;x.beginPath();x.arc(cx,cy,r1,a0,a0+SG);x.arc(cx,cy,r0,a0+SG,a0,true);x.closePath();x.strokeStyle='#ffe27a';x.lineWidth=4;x.shadowColor='#ffe27a';x.shadowBlur=14;x.stroke();x.shadowBlur=0}
x.strokeStyle='#d4af37';x.lineWidth=3;x.beginPath();x.arc(cx,cy,r0,0,TAU);x.stroke();
g=x.createRadialGradient(cx-30,cy-30,8,cx,cy,r0);g.addColorStop(0,'#46527c');g.addColorStop(.6,'#1a2038');g.addColorStop(1,'#0a0e1c');x.fillStyle=g;x.beginPath();x.arc(cx,cy,r0-2,0,TAU);x.fill();
x.save();x.translate(cx,cy);x.rotate(S.wa);x.strokeStyle='#d4af37';x.fillStyle='#d4af37';x.lineWidth=7;x.lineCap='round';for(let k=0;k<4;k++){x.rotate(Math.PI/2);x.beginPath();x.moveTo(0,-24);x.lineTo(0,-r0+20);x.stroke();x.beginPath();x.arc(0,-r0+20,9,0,TAU);x.fill()}x.restore();
g=x.createRadialGradient(cx-8,cy-8,3,cx,cy,30);g.addColorStop(0,'#fff3b0');g.addColorStop(1,'#a9811c');x.fillStyle=g;x.beginPath();x.arc(cx,cy,28,0,TAU);x.fill();x.fillStyle='#6b4a00';x.beginPath();x.arc(cx,cy,7,0,TAU);x.fill();
const bx=cx+S.br*Math.sin(S.ba),by=cy-S.br*Math.cos(S.ba);g=x.createRadialGradient(bx-3,by-3,1,bx,by,9);g.addColorStop(0,'#fff');g.addColorStop(1,'#b9c2d8');x.shadowColor='rgba(0,0,0,.7)';x.shadowBlur=8;x.fillStyle=g;x.beginPath();x.arc(bx,by,8,0,TAU);x.fill();x.shadowBlur=0};
S.draw();cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(S.busy)return;const b=take();if(!b)return;const n=Math.random()*37|0,idx=ORD.indexOf(n),e=$('#rn');S.busy=1;S.w=-1;$('#go').disabled=true;msg('');e.textContent='…';e.className='rr';
const wa0=S.wa,wa1=wa0+TAU*(2+Math.random()),ba1=wa1+(idx+.5)*SG,ba0=ba1+TAU*8,D=5200,t0=performance.now();
const f=now=>{const p=Math.min(1,(now-t0)/D),q=1-(1-p)**3,qb=1-(1-p)**2.6,d=Math.max(0,(p-.7)/.3),s=d*d*(3-2*d);
S.wa=wa0+(wa1-wa0)*q;S.ba=ba1+(ba0-ba1)*(1-qb);S.br=232-45*s+(d>0&&d<1?Math.sin(d*Math.PI*5)*(1-d)*6:0);S.draw();
if(p<1){S.raf=requestAnimationFrame(f);return}
S.wa%=TAU;S.ba=S.wa+(idx+.5)*SG;S.w=idx;S.br=187;S.draw();S.h.unshift(n);S.h.length=Math.min(S.h.length,10);$('#rh').innerHTML=S.h.map(v=>`<i style="background:${rcol(v)}">${v}</i>`).join('');
e.textContent=n;e.className='rr '+(n==0?'G':RED.includes(n)?'R':'B');
const k=S.k,rb=RB.find(y=>y[0]==k),w=k=='R'?RED.includes(n):k=='B'?n>0&&!RED.includes(n):k=='E'?n>0&&n%2==0:k=='O'?n%2==1:k=='1'?n>=1&&n<=12:k=='2'?n>=13&&n<=24:k=='3'?n>=25:n==0;
S.busy=0;$('#go').disabled=false;done(b,w?rb[2]:0)};
S.raf=requestAnimationFrame(f)},lock:()=>S.busy},

{n:'Slots',i:'🎰',go:'Spinn',
ctrl:`<div class="stats" style="line-height:1.7">Tre like:<br>🍒 4× · 🍋 8× · 🔔 20×<br>💎 60× · 7️⃣ 250×<br>Par: 0.5× (to 🍒: 0.8×)</div>`,
stage:`<div class="cab" id="cab"><div class="mq">★ CASINO VON-GROVENFELT ★</div><div class="slrow"><div class="reels"><div class="reel" id="r0">🍒</div><div class="reel" id="r1">🍋</div><div class="reel" id="r2">🔔</div></div><div class="lev" id="lev" title="Dra spaken ned"><div class="rod"></div><div class="base"></div><div class="ball"></div></div></div><div class="stats" style="margin-top:10px">Dra spaken ned eller trykk Spinn</div></div>`,
init(){S={};const lv=$('#lev'),ball=lv.querySelector('.ball');let y0=null,dd=0;
 const set=d=>{dd=Math.max(0,Math.min(90,d));ball.style.transform='translateY('+dd+'px)'};
 lv.onpointerdown=e=>{y0=e.clientY;dd=0;lv.classList.add('drag');lv.setPointerCapture(e.pointerId)};
 lv.onpointermove=e=>{if(y0!=null)set(e.clientY-y0)};
 const up=()=>{if(y0==null)return;y0=null;const pulled=dd>40;lv.classList.remove('drag');set(0);if(pulled&&cur&&cur.n=='Slots')cur.act()};
 lv.onpointerup=up;lv.onpointercancel=up},
act(){if(S.busy)return;const b=take();if(!b)return;const f=[0,1,2].map(()=>SY[Math.random()*21|0]);S.busy=1;$('#go').disabled=true;msg('');
$$('.reel').forEach(r=>r.classList.add('sp'));
const iv=[0,1,2].map(i=>setInterval(()=>$('#r'+i).textContent=SY[Math.random()*21|0],70));
[0,1,2].forEach(i=>setTimeout(()=>{clearInterval(iv[i]);$('#r'+i).textContent=f[i];$('#r'+i).classList.remove('sp');
if(i==2){let m=0;const[a,c,d]=f;if(a==c&&c==d)m=SP[a];else if(a==c||a==d||c==d){const p=a==c||a==d?a:c;m=p=='🍒'?.8:.5}S.busy=0;$('#go').disabled=false;
 if(m>0&&$('#cab')){$('#cab').classList.add('hit');setTimeout(()=>$('#cab')&&$('#cab').classList.remove('hit'),1600)}
 done(b,m)}},700+i*450))},lock:()=>S.busy},

{n:'Kyllingveien',i:'🐔',go:'Start spill',
ctrl:`<label>Auto cashout etter hopp (0 = av)</label><input type="text" id="cao" value="0"><label>Vanskelighet</label><div class="row seg wrap" id="sg"><button data-d=".9">Lett</button><button class="on" data-d=".8">Middels</button><button data-d=".66">Vanskelig</button><button data-d=".5">Ekstrem</button></div><div class="stats" id="ci"></div><div class="stats">Hopp over vei etter vei. Hvert hopp kan ende i en bil. Ta ut før det smeller.</div>`,
stage:`<canvas id="cc" width="640" height="300"></canvas><button class="ghost" id="hop" disabled style="padding:12px 34px;font-weight:800;font-size:16px">Hopp →</button>`,
init(){const N=15,LW=96,W=640,H=300,CY=180,HD=380,x=$('#cc').getContext('2d'),CC=['#e63946','#f4a261','#4cc9f0','#ffd166','#b5179e','#06d6a0'];
S={on:0,k:0,d:.8,pos:0,cam:0,st:'idle',cars:[],fin:0,raf:0};
const M=k=>.99/S.d**k,lab=m=>m>=100?Math.round(m).toLocaleString('nb-NO')+'×':m.toFixed(2)+'×';
const info=()=>{$('#ci').textContent=S.on?(S.k<N?(S.k?`Nå ${lab(M(S.k))} · `:'')+`Neste ${lab(M(S.k+1))}`:''):`Sjanse per hopp: ${Math.round(S.d*100)} % · Maks ${lab(M(N))}`;$('#go').textContent=S.on?(S.k?`Ta ut ${fmt(S.b*M(S.k))} kr`:'Hopp for å starte'):'Start spill'};
S.info=info;
$$('#sg button').forEach(b=>b.onclick=()=>{if(S.on)return;S.d=+b.dataset.d;$$('#sg button').forEach(y=>y.classList.toggle('on',y==b));info()});
const end=m=>{S.on=0;S.st='over';S.fin=m>0?1:2;$('#hop').disabled=true;$('#go').disabled=false;info();done(S.b,m)};
S.cash=()=>end(M(S.k));
$('#hop').onclick=()=>{if(!S.on||S.st!='idle')return;const t=performance.now();S.ok=Math.random()<S.d;S.from=S.k;S.st='hop';S.t0=t;$('#hop').disabled=$('#go').disabled=true;
if(!S.ok){const dir=Math.random()<.5?1:-1;S.cars.push({l:S.k+1,dir,c:CC[Math.random()*6|0],y0:CY-dir*560*HD/1000,t0:t})}};
const car=(cx,cy,dir,c)=>{x.fillStyle=c;x.beginPath();x[x.roundRect?'roundRect':'rect'](cx-17,cy-32,34,64,8);x.fill();x.fillStyle='rgba(0,0,0,.3)';x.fillRect(cx-13,cy-14,26,26);x.fillStyle='#a9dcff';x.fillRect(cx-12,cy+dir*11-3,24,6);x.fillStyle='#fff3a0';let f=cy+dir*31;x.fillRect(cx-14,f-2,7,4);x.fillRect(cx+7,f-2,7,4);x.fillStyle='#ff3b3b';f=cy-dir*31;x.fillRect(cx-14,f-2,7,4);x.fillRect(cx+7,f-2,7,4)};
const loop=now=>{
if(S.st=='hop'||S.st=='fin'){const p=Math.min(1,Math.max(0,(now-S.t0)/HD));S.pos=S.from+p;if(p>=1){
if(S.st=='fin')end(M(N));
else if(S.ok){S.k++;S.pos=S.k;if(S.k>1&&Math.random()<.5)S.cars.push({l:S.k-1,dir:S.k%2?1:-1,c:CC[Math.random()*6|0],y0:S.k%2?-40:H+40,t0:now});
if(S.k>=N){S.st='fin';S.from=N;S.t0=now}else{S.st='idle';$('#hop').disabled=$('#go').disabled=false;info();if(S.auto&&S.k>=S.auto)S.cash()}}
else{S.st='dead';S.fin=2;setTimeout(()=>end(0),700)}}}
S.cam+=(Math.max(0,S.pos*LW-130)-S.cam)*.12;const cam=S.cam;
x.clearRect(0,0,W,H);
for(let i=Math.max(0,Math.floor(cam/LW));i<=Math.min(N+1,Math.floor(cam/LW)+8);i++){const lx=i*LW-cam,road=i>=1&&i<=N,pass=road&&i<=S.k&&(S.on||S.fin==1);
x.fillStyle=road?(pass?'#1c4a3d':'#242a40'):'#1f6b3a';x.fillRect(lx,0,LW+1,H);
if(road){x.fillStyle='rgba(255,255,255,.15)';for(let y=8;y<H;y+=30)x.fillRect(lx,y,2,16);x.fillStyle='rgba(255,255,255,.07)';x.beginPath();x.arc(lx+LW/2,CY,20,0,TAU);x.fill();
const m=M(i);x.font='800 13px system-ui,sans-serif';x.textAlign='center';x.textBaseline='alphabetic';x.fillStyle=pass?'#3df5b0':col(m);x.fillText(lab(m),lx+LW/2,24)}
else{x.font='34px serif';x.textAlign='center';x.textBaseline='middle';x.fillText(i?'🏁':'🌱',lx+LW/2,H/2-60);x.textBaseline='alphabetic'}}
S.cars=S.cars.filter(c=>{const y=c.y0+c.dir*560*(now-c.t0)/1000;if(c.dir>0?y>H+60:y<-60)return false;car(c.l*LW+LW/2-cam,y,c.dir,c.c);return true});
const cx=S.pos*LW+LW/2-cam,hp=S.st=='hop'||S.st=='fin'?Math.min(1,Math.max(0,(now-S.t0)/HD)):0,cy=CY-Math.sin(Math.PI*hp)*36+(S.st=='idle'?Math.sin(now/180)*2:0);
x.fillStyle='rgba(0,0,0,.35)';x.beginPath();x.ellipse(cx,CY+22,18,6,0,0,TAU);x.fill();
x.font='42px serif';x.textAlign='center';x.textBaseline='middle';
if(S.fin==2){x.save();x.translate(cx,CY+10);x.scale(1.3,.35);x.fillText('🐔',0,0);x.restore();x.font='46px serif';x.fillText('💥',cx,CY-14)}
else{x.fillText('🐔',cx,cy);if(S.fin==1)x.fillText('🎉',cx,CY-44)}
x.textBaseline='alphabetic';
S.raf=requestAnimationFrame(loop)};
info();S.raf=requestAnimationFrame(loop);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(!S.on){const b=take();if(!b)return;S.b=b;S.on=1;S.k=0;S.pos=0;const ca=$('#cao');S.auto=ca?Math.max(0,Math.floor(+ca.value)||0):0;S.cam=0;S.st='idle';S.fin=0;S.cars=[];$('#hop').disabled=false;msg('');S.info()}else if(S.k>0&&S.st=='idle')S.cash()},lock:()=>S.on},
{n:'3 Card Poker',i:'🂡',go:'Ante',
ctrl:`<div class="stats">Legg ante først. Deretter Play (like stor innsats) eller Fold. Dealer må ha Dame eller bedre for å kvalifisere.</div><div class="stats" style="line-height:1.7">Ante-bonus: Straight flush 5× · Tre like 4× · Straight 1×</div>`,
stage:`<div class="stats">Dealer</div><div class="pcs" id="t3dl" style="justify-content:center;min-height:76px"></div><div class="stats">Du</div><div class="pcs" id="t3pl" style="justify-content:center;min-height:76px"></div><div class="row wrap" style="width:100%;max-width:360px;margin-top:8px"><button class="ghost" id="t3p" disabled>Play</button><button class="ghost" id="t3f" disabled>Fold</button></div><div class="stats" id="t3s"></div>`,
init(){S={ph:0,a:0};$('#t3p').onclick=()=>{if(S.ph!=1)return;if(bal<S.a)return msg('Ikke nok saldo','l');bal-=S.a;setBal();t3end(true)};$('#t3f').onclick=()=>{if(S.ph==1)t3end(false)}},
act(){if(S.ph!=0)return;const b=take();if(!b)return;const dk=[];for(let r=2;r<=14;r++)for(const s of 'shdc')dk.push([r,s]);dk.sort(()=>Math.random()-.5);S.a=b;S.p=[dk.pop(),dk.pop(),dk.pop()];S.d=[dk.pop(),dk.pop(),dk.pop()];S.ph=1;t3view(false);$('#t3p').disabled=$('#t3f').disabled=false;$('#go').disabled=true;$('#t3s').textContent='Ante '+fmt(b)+' kr · velg Play eller Fold';msg('')},
lock:()=>S.ph==1},
{n:'Horse Betting',i:'🐎',go:'Race',
ctrl:`<label>Velg hest</label><div class="row seg wrap" id="sg">${HN.map((h,i)=>`<button${i?'':' class="on"'} data-h="${i}">${h} · ${(0.95/HP[i]).toFixed(2)}×</button>`).join('')}</div><div class="stats">Hesten som kommer først vinner. 5 % husfordel.</div>`,
stage:`<canvas id="ht" width="640" height="320" style="max-width:640px"></canvas>`,
init(){const c=$('#ht'),x=c.getContext('2d'),W=640,H=320,LH=H/5,FX=560,COL=['#e63946','#f4a261','#2a9d8f','#e9c46a','#9b5de5'];
 S={h:0,busy:0,t0:0,dur:[0,0,0,0,0],msg:'',raf:0};
 $$('#sg button').forEach(b=>b.onclick=()=>{if(S.busy)return;S.h=+b.dataset.h;$$('#sg button').forEach(y=>y.classList.toggle('on',y==b))});
 const draw=now=>{
  const t=S.busy?now-S.t0:0;
  x.clearRect(0,0,W,H);
  for(let i=0;i<5;i++){const y=i*LH;
   x.fillStyle=i%2?'#34894a':'#2d7a3a';x.fillRect(0,y,W,LH);
   x.fillStyle='rgba(255,255,255,.06)';for(let k=0;k<W;k+=40)x.fillRect(k,y+LH-6,20,2);
   x.strokeStyle=i==S.h?'#ffe27a':'rgba(255,255,255,.18)';x.lineWidth=i==S.h?3:1;x.strokeRect(1,y+1,W-2,LH-2);
   x.fillStyle='#ffffff';x.font='700 13px system-ui,sans-serif';x.textAlign='left';x.textBaseline='middle';
   x.fillText(`${HN[i]} · ${(0.95/HP[i]).toFixed(2)}×`,8,y+LH/2);
   const p=S.busy?Math.min(1,t/S.dur[i]):0;
   const fx=90+p*(FX-100);
   if(S.busy&&p<1){for(let k=0;k<4;k++){x.fillStyle='rgba(255,255,255,'+(0.35-k*0.07)+')';x.beginPath();x.arc(fx-22-k*12,y+LH/2+(k%2?6:-4)+Math.sin(now/90+k)*2,4+k*1.5,0,7);x.fill()}}
   const bob=S.busy&&p<1?Math.sin(now/70+i*1.3)*3:0;
   x.fillStyle=COL[i];x.beginPath();x.roundRect?x.roundRect(fx-26,y+LH/2-14,12,8,3):x.rect(fx-26,y+LH/2-14,12,8);x.fill();
   x.font='34px serif';x.textAlign='center';x.textBaseline='middle';x.fillText('🐎',fx,y+LH/2+bob);
  }
  for(let i=0;i<5;i++)for(let k=0;k<4;k++){x.fillStyle=(i+k)%2?'#ffffff':'#111111';x.fillRect(FX+8+k*6,i*LH,6,LH)}
  if(S.msg){x.fillStyle='rgba(0,0,0,.65)';x.fillRect(W/2-190,6,380,30);x.fillStyle='#ffe27a';x.font='800 16px system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(S.msg,W/2,21)}
  S.raf=requestAnimationFrame(draw)};
 S.raf=requestAnimationFrame(draw);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(S.busy)return;const b=take();if(!b)return;S.busy=1;S.msg='';$('#go').disabled=true;
 const r=Math.random();let w=HP.length-1,acc=0;for(let i=0;i<HP.length;i++){acc+=HP[i];if(r<acc){w=i;break}}
 const base=3500+Math.random()*800;S.dur=HN.map((_,i)=>i==w?base*.85:base*(1+Math.random()*.25));S.t0=performance.now();
 const pick=S.h;
 const f=now=>{if(now-S.t0<S.dur[w]+500)return requestAnimationFrame(f);S.busy=0;S.msg=`🏆 ${HN[w]} wins!`;$('#go').disabled=false;done(b,pick==w?0.95/HP[w]:0)};
 requestAnimationFrame(f)},
lock:()=>S.busy},
{n:'Dig for chests',i:'⛏️',go:'Klikk en kiste',
ctrl:`<div class="stats">Legg inn innstats, og klikk på en kiste i bakken. Jo dypere kisten ligger, desto større multiplikator, men også høyere risiko for at det raser sammen.</div><div class="stats">Nivå 1 er grunnest, nivå 5 er dypest.</div>`,
stage:`<canvas id="dg" width="640" height="380" style="max-width:640px;cursor:pointer"></canvas>`,
init(){const c=$('#dg'),x=c.getContext('2d'),W=640,H=380;
 const LV=[.8,.65,.5,.35,.2].map(p=>({p,f:.95/p,lo:.95/p*.7,hi:.95/p*1.3}));
 const sf=px=>70+18*Math.sin(px/70)+10*Math.sin(px/23);
 const mk=()=>{const a=[];for(let i=0;i<14;i++){const px=40+i*(560/13)+(Math.random()*16-8);const l=1+Math.floor(Math.random()*5);a.push({x:px,l,y:Math.min(H-18,sf(px)+46+(l-1)*52),st:'c',ok:false})}return a};
 S={busy:0,ch:mk(),dig:null,res:null,raf:0};
 c.onclick=e=>{if(S.busy)return;const r=c.getBoundingClientRect(),mx=(e.clientX-r.left)*W/r.width,my=(e.clientY-r.top)*H/r.height;
  if(!S.ch.some(q=>q.st=='c'))S.ch=mk();
  const k=S.ch.find(q=>q.st=='c'&&Math.hypot(q.x-mx,q.y-my)<22);if(!k)return;
  const b=take();if(!b)return;
  const L=LV[k.l-1],ok=Math.random()<L.p,m=L.f*(0.7+0.6*Math.random());
  S.busy=1;S.res=null;S.dig={k,b,ok,m,t0:performance.now()};k.st='d';msg('');$('#go').disabled=true};
 const chest=(k,glow)=>{const col=['#6ee7b7','#a7f3d0','#fde68a','#fca5a5','#f87171'][k.l-1];
  x.fillStyle='rgba(0,0,0,.4)';x.beginPath();x.ellipse(k.x,k.y+12,18,5,0,0,7);x.fill();
  if(glow){x.shadowColor='#ffe27a';x.shadowBlur=22}
  x.fillStyle='#8a5a2b';x.fillRect(k.x-17,k.y-10,34,22);
  x.fillStyle='#d4a017';x.fillRect(k.x-17,k.y-2,34,3);x.fillRect(k.x-3,k.y-6,6,8);
  x.shadowBlur=0;
  x.fillStyle=col;x.font='700 11px system-ui,sans-serif';x.textAlign='center';x.textBaseline='alphabetic';x.fillText('L'+k.l,k.x,k.y-16)};
 const draw=now=>{
  x.fillStyle='#8fd3ff';x.fillRect(0,0,W,H);
  x.fillStyle='#f6f0c8';x.beginPath();x.arc(580,50,26,0,7);x.fill();
  const hg=x.createLinearGradient(0,80,0,H);hg.addColorStop(0,'#8a5a2b');hg.addColorStop(.5,'#5a3a1e');hg.addColorStop(1,'#2b1a0c');
  x.fillStyle=hg;x.beginPath();x.moveTo(0,H);for(let px=0;px<=W;px+=6)x.lineTo(px,sf(px));x.lineTo(W,H);x.closePath();x.fill();
  x.strokeStyle='#4caf50';x.lineWidth=6;x.beginPath();for(let px=0;px<=W;px+=6){if(px)x.lineTo(px,sf(px));else x.moveTo(px,sf(px))}x.stroke();
  x.fillStyle='rgba(0,0,0,.18)';for(let i=0;i<60;i++){const px=(i*97)%W,py=90+((i*53)%260);if(py>sf(px)+6)x.fillRect(px,py,3,2)}
  S.ch.forEach(k=>{
   if(k.st=='o'){x.font='24px serif';x.textAlign='center';x.textBaseline='middle';x.fillText(k.ok?'💰':'🪨',k.x,k.y);return}
   if(k.st=='c')chest(k,false)});
  const d=S.dig;
  if(d){const p=Math.min(1,(now-d.t0)/900),sy=sf(d.k.x),ty=d.k.y-12,cy=sy+(ty-sy)*p;
   x.fillStyle='rgba(40,22,8,.92)';x.fillRect(d.k.x-9,sy,18,cy-sy);
   for(let j=0;j<5;j++){x.fillStyle='#7a4e24';x.fillRect(d.k.x-16+Math.random()*32,cy+Math.random()*10,3,3)}
   x.font='26px serif';x.textAlign='center';x.textBaseline='middle';x.fillText('⛏️',d.k.x,cy-16);
   if(p>=1){S.dig=null;S.busy=0;d.k.st='o';d.k.ok=d.ok;const w=d.ok?d.m:0;
    S.res={ok:d.ok,m:d.m,b:d.b};$('#go').disabled=false;done(d.b,w)}}
  if(S.res){const r=S.res;x.fillStyle='rgba(0,0,0,.6)';x.fillRect(W/2-200,8,400,30);x.textAlign='center';x.textBaseline='middle';x.font='800 15px system-ui,sans-serif';
   x.fillStyle=r.ok?'#3df5b0':'#ff4d6d';x.fillText(r.ok?`Funn! ${r.m.toFixed(2)}× · klikk en ny kiste`:'Rasap! Innsatsen er tapt',W/2,23)}
  x.fillStyle='rgba(0,0,0,.55)';x.fillRect(8,8,214,112);x.textAlign='left';x.textBaseline='middle';x.font='700 12px system-ui,sans-serif';
  LV.forEach((L,i)=>{x.fillStyle=['#6ee7b7','#a7f3d0','#fde68a','#fca5a5','#f87171'][i];x.fillText(`Nivå ${i+1} · ${Math.round(L.p*100)} % · ${L.lo.toFixed(2)}–${L.hi.toFixed(2)}×`,16,26+i*20)});
  S.raf=requestAnimationFrame(draw)};
 S.raf=requestAnimationFrame(draw);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(S.busy)return;msg('Klikk på en kiste i bakken for å grave')},
lock:()=>S.busy},
{n:'Skyhopp',i:'✈️',go:'Start flyet',
ctrl:`<label>Vanskelighet</label><div class="row seg wrap" id="sg"><button data-d=".85">Lett</button><button class="on" data-d=".75">Middels</button><button data-d=".6">Vanskelig</button></div><label>Auto cashout etter skyer (0 = av)</label><input type="text" id="cao" value="0"><div class="stats" id="si"></div><div class="stats">Trykk mellomrom for å hoppe til neste sky. Jo flere skyer, jo høyere multiplikator. Går du glipp av en sky, faller flyet i havet og innsatsen er tapt.</div>`,
stage:`<canvas id="sk" width="640" height="300" style="max-width:640px"></canvas><button class="ghost" id="hop" disabled style="padding:12px 34px;font-weight:800;font-size:16px">Hopp →</button>`,
init(){const x=$('#sk').getContext('2d'),W=640,H=300,SEA=262,CY=110,STEP=110,HD=600,FD=800;
S={on:0,k:0,d:.75,pos:0,from:0,cam:0,st:'idle',ok:false,t0:0,auto:0,b:0,fin:0,raf:0};
const M=k=>.99/S.d**k,lab=m=>m.toFixed(2)+'×';
const info=()=>{$('#si').textContent=S.on?(S.k?`Nå ${lab(M(S.k))} · `:'')+`Neste ${lab(M(S.k+1))}`:`Sjanse per sky: ${Math.round(S.d*100)} %`;$('#go').textContent=S.on?(S.k?`Ta ut ${fmt(S.b*M(S.k))} kr`:'Hopp for å starte'):'Start flyet'};
S.info=info;
const end=m=>{S.on=0;S.st='over';S.fin=m>0?1:2;$('#hop').disabled=true;$('#go').disabled=false;info();done(S.b,m)};
S.cash=()=>{if(S.on&&S.st=='idle'&&S.k>0)end(M(S.k))};
S.hop=()=>{if(!S.on||S.st!='idle')return;S.from=S.pos;S.ok=Math.random()<S.d;S.st='hop';S.t0=performance.now();$('#hop').disabled=true;$('#go').disabled=true};
$('#hop').onclick=S.hop;
$$('#sg button').forEach(b=>b.onclick=()=>{if(S.on)return;S.d=+b.dataset.d;$$('#sg button').forEach(y=>y.classList.toggle('on',y==b));info()});
const loop=now=>{
 let p=0;
 if(S.st=='hop'){p=Math.min(1,(now-S.t0)/HD);
  if(p>=1){if(S.ok){S.k++;S.pos=S.k;S.st='idle';if(S.auto&&S.k>=S.auto)S.cash();else{$('#hop').disabled=false;$('#go').disabled=false;info()}}
   else{S.st='fall';S.t0=now}}}
 else if(S.st=='fall'){if(now-S.t0>=FD){S.st='over';end(0)}}
 let px=S.pos*STEP,py=CY;
 if(S.st=='hop'){px=(S.from+(S.ok?p:.45*p))*STEP;py=CY-Math.sin(Math.PI*p)*55}
 else if(S.st=='fall'){const f=Math.min(1,(now-S.t0)/FD);px=(S.from+.45)*STEP;py=CY+f*(SEA-CY)}
 else if(S.st=='over'&&S.fin==2){px=(S.from+.45)*STEP;py=SEA-6}
 S.cam+=(Math.max(0,px-200)-S.cam)*.12;
 const c=S.cam;
 const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#2a6fd6');g.addColorStop(1,'#9ad8ff');x.fillStyle=g;x.fillRect(0,0,W,H);
 x.fillStyle='#0d5a8a';x.fillRect(0,SEA,W,H-SEA);
 x.fillStyle='rgba(255,255,255,.25)';for(let k=0;k<6;k++)x.fillRect(0,SEA+6+k*6,W,2);
 x.font='800 13px system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';
 for(let i=1;i<=60;i++){const cx=i*STEP-c;if(cx<-90||cx>W+90)continue;const cy=CY+52+((i*37)%3)*16;
  x.fillStyle='rgba(255,255,255,.96)';x.beginPath();x.arc(cx,cy,24,0,7);x.arc(cx+24,cy-8,20,0,7);x.arc(cx-22,cy-3,18,0,7);x.arc(cx+4,cy+8,20,0,7);x.fill();
  x.fillStyle=i<=S.k?'#3df5b0':'#ffffff';x.fillText(lab(M(i)),cx,cy-34)}
 x.font='44px serif';x.fillText('🚢',-c+40,SEA-14);
 x.fillText('✈️',px-c,py);
 x.textBaseline='alphabetic';
 S.raf=requestAnimationFrame(loop)};
S.raf=requestAnimationFrame(loop);cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(!S.on){const b=take();if(!b)return;const ca=$('#cao');S.auto=ca?Math.max(0,Math.floor(+ca.value)||0):0;S.b=b;S.on=1;S.k=0;S.pos=0;S.from=0;S.st='idle';msg('');$('#hop').disabled=false;S.info()}else if(S.k>0&&S.st=='idle')S.cash()},
lock:()=>S.on},
{n:'Lykkehjul',i:'🌀',go:'Snurr hjulet',
ctrl:`<label>Velg farge</label><div class="wh-pick" id="wp">${WHL.filter(w=>w.n!='Tapt').map(w=>`<button data-c="${w.n}" style="--c:${w.c}"><i></i>${w.n}<small>${w.m}×</small></button>`).join('')}</div><div class="stats" id="wo"></div>`,
stage:`<div class="wh"><div class="wh-box"><canvas id="whc"></canvas><div class="wh-ptr"></div></div><div class="wh-res" id="whr">Velg farge og snurr hjulet</div></div>`,
init(){S={pick:'Rød',rot:0,on:0};whDraw(0);
 const o=()=>{const w=WHM(S.pick);$('#wo').textContent=`Sjanse ${(w.k/24*100).toFixed(1)} % · ${w.m}× · tilbakebetaling ca. ${(WHL.reduce((a,x)=>a+x.k*x.m,0)/24*100).toFixed(0)} %`};
 $$('#wp button').forEach(b=>b.classList.toggle('on',b.dataset.c==S.pick));
 $$('#wp button').forEach(b=>b.onclick=()=>{if(S.on)return;S.pick=b.dataset.c;$$('#wp button').forEach(x=>x.classList.toggle('on',x==b));o()});
 o();cleanup=()=>cancelAnimationFrame(S.raf)},
act(){if(S.on)return;const b=take();if(!b)return;S.on=1;const t=Math.floor(Math.random()*24),res=WSEG[t];$('#whr').textContent='Hjulet snurrer…';
 whSpin(t,()=>{S.on=0;const w=WHM(res),win=res==S.pick,m=win?w.m:0;
  if(res=='Gull'&&win)try{localStorage.setItem('fs_gold','1')}catch(e){}
  $('#whr').innerHTML=`Hjulet stoppet på <b style="color:${w.c}">${res==='Tapt'?'Tapt':res}</b>`;done(b,m)})},
lock:()=>S.on},

{n:'Terningsum',i:'⚄',go:'Kast terningene',
ctrl:`<label>Velg tall (2–12)</label><div class="sum-grid" id="dsg">${[2,3,4,5,6,7,8,9,10,11,12].map(s=>`<button data-s="${s}">${s}<small>${DSM(s).toFixed(2)}×</small></button>`).join('')}</div><div class="stats" id="dsi">Velg et tall og trykk kast</div>`,
stage:`<div class="dr-row"><div class="die" id="d1">⚅</div><div class="die" id="d2">⚅</div></div><div class="big" id="dsr">–</div>`,
init(){S={pick:0,on:0};
 $$('#dsg button').forEach(b=>b.onclick=()=>{if(S.on)return;S.pick=+b.dataset.s;$$('#dsg button').forEach(x=>x.classList.toggle('on',x==b));$('#dsi').textContent=`Sjanse ${((6-Math.abs(S.pick-7))/36*100).toFixed(1)} % · ${DSM(S.pick).toFixed(2)}×`});
 cleanup=()=>clearInterval(S.iv)},
act(){if(S.on)return;if(!S.pick)return msg('Velg et tall først','l');const b=take();if(!b)return;S.on=1;
 const a=1+(Math.random()*6|0),c=1+(Math.random()*6|0),pk=S.pick,n=$('#dsr'),d1=$('#d1'),d2=$('#d2');let k=0;n.textContent='…';n.style.color='';
 S.iv=setInterval(()=>{k++;d1.textContent=FACE[Math.random()*6|0];d2.textContent=FACE[Math.random()*6|0];
  if(k>=14){clearInterval(S.iv);d1.textContent=FACE[a-1];d2.textContent=FACE[c-1];const s=a+c,win=s==pk;n.textContent=s;n.style.color=C(win?'--g':'--r');S.on=0;done(b,win?DSM(pk):0)}},60)},
lock:()=>S.on},

{n:'Fotball',i:'⚽',go:'Spill kampen',
ctrl:`<label>Første mål</label><div class="row seg" id="fbf"><button data-f="h">${FBN.h}</button><button data-f="-">Ingen mål</button><button data-f="b">${FBN.b}</button></div><label>Vinner</label><div class="row seg" id="fbw"><button data-w="1">${FBN.h}</button><button data-w="X">Uavgjort</button><button data-w="2">${FBN.b}</button></div><div class="stats" id="fbo">Velg første mål og vinner</div>`,
stage:`<div class="fb"><div class="fb-hd"><span>${FBN.h}</span><b id="fbs">0 – 0</b><span>${FBN.b}</span></div><div class="fb-min" id="fbm">Kampen er ikke startet</div><div class="fb-pitch"><b id="fbb">⚽</b></div><div class="fb-log" id="fbl"></div></div>`,
init(){S={f:null,w:null,on:0};fbProbs();
 const bad=()=>S.f=='-'&&S.w!='X';const up=()=>{if(!S.f||!S.w){$('#fbo').textContent='Velg første mål og vinner';return}if(bad()){$('#fbo').textContent='Umulig: uten mål blir det uavgjort';return}const p=fbProbs()[S.f+S.w]||0;$('#fbo').textContent=`Kombinasjon ${(p*100).toFixed(1)} % · ${fbM(S.f,S.w).toFixed(2)}×`};
 $$('#fbf button').forEach(b=>b.onclick=()=>{if(S.on)return;S.f=b.dataset.f;$$('#fbf button').forEach(x=>x.classList.toggle('on',x==b));up()});
 $$('#fbw button').forEach(b=>b.onclick=()=>{if(S.on)return;S.w=b.dataset.w;$$('#fbw button').forEach(x=>x.classList.toggle('on',x==b));up()});
 cleanup=()=>clearInterval(S.iv)},
act(){if(S.on)return;if(!S.f||!S.w)return msg('Velg første mål og vinner','l');if(S.f=='-'&&S.w!='X')return msg('Umulig kombinasjon: uten mål blir det uavgjort','l');const b=take();if(!b)return;
 const m=fbM(S.f,S.w),r=fbSim();S.on=1;let t=0,hg=0,ag=0,k=0;const s=$('#fbs'),mi=$('#fbm'),ba=$('#fbb'),lg=$('#fbl');s.textContent='0 – 0';lg.innerHTML='';
 S.iv=setInterval(()=>{t++;mi.textContent=t<90?t+"'":'Slutt';ba.style.left=(t/90*100)+'%';
  while(k<r.ev.length&&r.ev[k][0]<=t){const mn=r.ev[k][0],sd=r.ev[k][1];k++;if(sd=='h')hg++;else ag++;s.textContent=hg+' – '+ag;lg.insertAdjacentHTML('afterbegin',`<div class="fb-g">${mn}' ⚽ ${sd=='h'?FBN.h:FBN.b}</div>`)}
  if(t>=90){clearInterval(S.iv);S.on=0;const win=r.f==S.f&&r.w==S.w;mi.textContent='Full tid · '+hg+' – '+ag;done(b,win?m:0)}},70)},
lock:()=>S.on},

{n:'Skrapelodd',i:'🎟️',go:'Kjøp skrapelodd',
ctrl:`<div class="sc-tab">${SCS.slice().reverse().map(t=>`<div><span>${t.s} ×3</span><b>${t.m}×</b><small>ca. 1 av ${Math.round(1/t.p)}</small></div>`).join('')}</div><div class="stats">Tre like på skrapeloddet gir gevinst. Tilbakebetaling ca. ${SCRTP()} %. Trykk «Vis alt» for å avsløre resten.</div>`,
stage:`<div class="sc"><div class="sc-hd" id="sch">Trykk «Kjøp skrapelodd» for å starte</div><div class="sc-grid" id="scg"></div></div>`,
init(){S={on:0,cov:[],cells:[],b:0,t:null};cleanup=()=>{}},
act(){if(S.on){S.cov.forEach(c=>c.classList.add('off'));return scEnd()}
 const b=take();if(!b)return;const t=scRoll();S.b=b;S.t=t;S.cells=scGrid(t);S.on=1;
 $('#scg').innerHTML=S.cells.map((s,i)=>`<div class="sc-c"><span>${s}</span><div class="cov" data-i="${i}">?</div></div>`).join('');
 S.cov=[...$('#scg').querySelectorAll('.cov')];let open=0;
 S.cov.forEach(c=>c.onclick=()=>{if(!S.on||c.classList.contains('off'))return;c.classList.add('off');open++;if(open==9)scEnd()});
 $('#sch').textContent='Skrap feltene for å avsløre';$('#go').textContent='Vis alt';msg('')},
lock:()=>S.on},
{n:'Pumpen',i:'🎈',go:'Pump',
ctrl:`<div class="stats" id="pmi">Hver pump gjør ballongen større – og farligere.</div><button class="ghost pm-cash" id="pmc" disabled>Ta ut gevinst</button>`,
stage:`<div class="pm"><div class="pm-stage"><svg viewBox="0 0 200 270" class="pm-b" id="pmb"><defs><radialGradient id="pmg" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#fff8d0"/><stop offset=".22" stop-color="#ffd23f"/><stop offset=".7" stop-color="#e0303f"/><stop offset="1" stop-color="#4a0010"/></radialGradient></defs><path d="M100 226 Q86 246 104 262 Q112 268 100 270" stroke="#d4af37" stroke-width="2" fill="none"/><ellipse cx="100" cy="112" rx="70" ry="88" fill="url(#pmg)"/><path d="M93 200 L107 200 L100 214 Z" fill="#7a0014"/><ellipse cx="74" cy="72" rx="14" ry="24" fill="rgba(255,255,255,.4)" transform="rotate(22 74 72)"/></svg><div class="pm-burst" id="pmx"></div></div><div class="big" id="pmv">1.00×</div><div class="pm-bar"><i id="pmbar"></i></div></div>`,
init(){S={on:0,k:0,b:0};$('#pmc').onclick=()=>pmCash();pmView()},
act(){if(S.on)return pmPump();const b=take();if(!b)return;S.b=b;S.on=1;S.k=0;$('#pmx').textContent='';$('#pmb').classList.remove('pm-pop');pmView();pmPump()},
lock:()=>S.on},

{n:'Drageturnet',i:'🐉',go:'Start',
ctrl:`<label>Vanskelighet</label><div class="row seg" id="dtd">${Object.entries(DT_DIFF).map(([k,v])=>`<button data-d="${k}"${k=='lett'?' class="on"':''}>${v.l.split(' · ')[0]}</button>`).join('')}</div><div class="stats" id="dti">Klatr opp gjennom tårnet. Velg riktig egg, og unngå dragen.</div><button class="ghost pm-cash" id="dtc" disabled>Ta ut gevinst</button>`,
stage:`<div class="dt" id="dtw"></div>`,
init(){S={on:0,lvl:0,d:'lett',rows:[],dead:null,picked:[],b:0};
 $$('#dtd button').forEach(b=>b.onclick=()=>{if(S.on)return;S.d=b.dataset.d;$$('#dtd button').forEach(x=>x.classList.toggle('on',x==b));$('#dti').textContent=DT_DIFF[S.d].l;dtRender()});
 $('#dtc').onclick=()=>dtCash();dtRender()},
act(){if(S.on)return;const cfg=DT_DIFF[S.d],b=take();if(!b)return;S.b=b;S.on=1;S.lvl=0;S.dead=null;S.picked=[];
 S.rows=Array.from({length:8},()=>{const set=new Set();while(set.size<cfg.t)set.add(Math.random()*cfg.n|0);return set});
 $$('#dtd button').forEach(x=>x.disabled=true);$('#dtc').disabled=false;$('#dti').textContent='Velg et egg på raden som lyser';dtRender()},
lock:()=>S.on},

{n:'Blackjack',i:'♣️',go:'Del ut',
ctrl:`<div class="bj-btns"><button class="ghost" id="bjh" disabled>Hit</button><button class="ghost" id="bjs" disabled>Stå</button><button class="ghost" id="bjd" disabled>Dobbel</button></div><div class="stats" id="bji">Blackjack betaler 3:2. Dealer står på 17.</div>`,
stage:`<div class="bj"><div class="bj-felt"><div class="bj-lbl">Dealer <span id="bjdt"></span></div><div class="bj-hand" id="bjdh"></div><div class="bj-res" id="bjr"></div><div class="bj-lbl">Du <span id="bjpt"></span></div><div class="bj-hand" id="bjph"></div></div></div>`,
init(){S={on:0,st:'idle',p:[],d:[],bet:0};
 $('#bjh').onclick=()=>bjHit();$('#bjs').onclick=()=>bjStand();$('#bjd').onclick=()=>bjDouble();bjRender()},
act(){if(S.on)return;const b=take();if(!b)return;S.bet=b;S.on=1;S.st='play';S.p=[bjDraw(),bjDraw()];S.d=[bjDraw(),bjDraw()];$('#bjr').textContent='';$('#go').disabled=true;
 const pn=bjT(S.p),dn=bjT(S.d);
 if(dn==21){S.st='end';return bjEnd(0,'Dealer har blackjack')}
 if(pn==21){S.st='end';return bjEnd(2.5,'Blackjack!')}
 bjRender()},
lock:()=>S.on},

];
const DB={n:'Dashboard',dash:1,v:1,go:'',ctrl:'',stage:'',init(){dash()},act(){},lock:()=>0};
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),cl=s=>s.replace(/\s+/g,' ').trim().slice(0,20);
let NAME='',NET=null,BD={},LAST='',EVQ=[],PU=0,LT='peak',NMSG='',APW='',ID='';
try{NAME=cl(localStorage.getItem('fs_name')||'')}catch(e){}
if(!NAME)NAME='Spiller'+(100+Math.random()*900|0);
try{localStorage.setItem('fs_name',NAME);ID=localStorage.getItem('fs_id')||''}catch(e){}
if(ID.length<8){ID=Math.random().toString(36).slice(2)+Date.now().toString(36)+Math.random().toString(36).slice(2);try{localStorage.setItem('fs_id',ID)}catch(e){}}
const api=async(p,o)=>{const r=await fetch(p,o);if(!r.ok)throw 0;return r.json()};
const ref=()=>{if(cur&&cur.refresh&&!(document.activeElement&&document.activeElement.id=='nm'))cur.refresh()};
function epochCheck(e){if(e===undefined)return;let s=null;try{s=localStorage.getItem('fs_epoch')}catch(x){}
 const se=+e,ce=s===null?null:+s;
 if(ce!==null&&se>ce){bal=1000;prof=0;ST={cur:fresh(),all:fresh(),hist:[1000],g:{}};ST.all.peak=1000;setBal();saveSt();
  if(cur&&cur.dash)dash();msg('Alle rekorder og penger er nullstilt av admin','w')}
 if(ce!==se){try{localStorage.setItem('fs_epoch',String(se))}catch(x){}}}
function applyGrants(list){if(!list||!list.length)return;let gl=0;try{gl=+localStorage.getItem('fs_gl')||0}catch(x){}
 let mx=gl,add=0;list.forEach(g=>{if(g.id>gl){add+=+g.amt;if(g.id>mx)mx=g.id}});
 if(mx>gl){try{localStorage.setItem('fs_gl',String(mx))}catch(x){}}
 if(add){bal=bal+add;setBal();saveSt();msg('Admin ga deg '+fmt(add)+' kr','w')}}
async function pull(){try{const j=await api('/api/board?id='+encodeURIComponent(ID)+'&ack='+encodeURIComponent(localStorage.getItem('fs_gl')||'0')),s=JSON.stringify(j),was=NET;epochCheck(j.epoch);applyGrants(j.grants);NET=1;if(s!==LAST||was!==1){LAST=s;BD=j;ref()}if(was!==1)push()}catch(e){if(NET!==0){NET=0;ref()}}}
const JH={'Content-Type':'application/json'},sc=o=>JSON.stringify(Object.assign({name:NAME,id:ID,peak:ST.all.peak,win:ST.all.win,mult:ST.all.mult},o));
function push(ev){if(NET!==1)return;if(ev){EVQ.push(ev);if(EVQ.length>10)EVQ.shift()}clearTimeout(PU);PU=setTimeout(()=>{const e=EVQ;EVQ=[];api('/api/score',{method:'POST',headers:JH,body:sc({evs:e})}).then(pull).catch(()=>{})},700)}
const board=k=>NET===1&&BD[k]?BD[k]:[{name:NAME,v:ST.all[k]}];
const FM={peak:v=>fmt(v)+' kr',win:v=>'+'+fmt(v)+' kr',mult:v=>(+v).toFixed(2)+'×'};
const TTL=n=>{const t=BD.titles&&BD.titles[n];return t?`<span class="ttl">${esc(t)}</span>`:''};
const rows=(a,k)=>a.map((x,i)=>`<div class="kr${x.name==NAME?' me':''}"><span>${i+1}. ${TTL(x.name)}${esc(x.name)}</span><b>${FM[k](x.v)}</b></div>`).join('');
const TAG=['Over eller under – du bestemmer oddsen','Sikt høyt og håp på det beste','Unngå minene, ta ut i tide','Ta ut før kurven krasjer','Slipp ballen og se hva som skjer','Krone eller mynt','Høyere eller lavere?','Europeisk roulettehjul med ball','Tre hjul, opptil 250×','Kryss veien – hvor langt tør du?','Slå dealeren med tre kort','Veddeløp med faste odds','Grav etter kister','Hopp mellom skyer fra et fly','Snurr hjulet og ramm gull','Gjett summen av to terninger','Gjett første mål og vinneren','Skrap og håp på tre like','Pump ballongen før den sprekker','Klatr tårnet og unngå dragen','Slå dealeren til 21'];
const HOF=[{w:'#Kristianzen',t:'Tournament 1',u:'Uke 51'},{w:'#helmerz',t:'Tournament 2',u:'Uke 51'}];
const HM={n:'Hjem',home:1,v:1,go:'',ctrl:'',stage:'',init(){hm()},refresh(){hm()},act(){},lock:()=>0};
function hm(){const A=ST.all,fd=NET===1&&BD.feed&&BD.feed.length?BD.feed.map(f=>`<div class="kr"><span>${+f.n>0?'🟢':'🔴'} ${TTL(f.name)}${esc(f.name)} · ${esc(f.g)} · ${(+f.m).toFixed(2)}×</span><b class="${+f.n>0?'w':'l'}">${+f.n>0?'+':'−'}${fmt(Math.abs(+f.n))} kr</b></div>`).join(''):`<div class="stats">${NET===1?'Ingen runder spilt ennå':'Ingen server funnet – start fakestake.py eller exe for live-feed'}</div>`;
$('#stage').innerHTML=`<div class="hm"><div class="hero"><div class="hl">${AVI()} Velkommen, ${esc(NAME)}</div><h1>CASINO <b>VON-GROVENFELT</b></h1><p>Kasino med lekepenger – ingen ekte verdi</p>
<div class="hk"><div><small>SALDO</small><b>${fmt(bal)} kr</b></div><div><small>REKORD · ALL TIME</small><b>${fmt(A.peak)} kr</b></div><div><small>RUNDER SPILT</small><b>${A.n}</b></div></div>
<div class="hk"><button class="ghost" data-v="d">📊 Dashboard</button><button class="ghost" data-v="l">🏆 Toppliste</button><button class="ghost" data-v="p">♠ Poker</button></div></div>
<h2>Velg et spill</h2><div class="gg">${games.map((g,i)=>`<button class="gc" data-i="${i}" style="--gc:${GCOL[i].split(',')[0]};--gc2:${GCOL[i].split(',')[1]}"><span>${g.i}</span><b>${g.n}</b><small>${TAG[i]}</small></button>`).join('')}</div>
<div class="dg"><div class="kp"><h3>Toppliste · høyeste saldo</h3>${rows(board('peak').slice(0,5),'peak')}</div><div class="kp"><h3>Live fra spillerne · gevinster og tap</h3>${fd}</div></div><div class="kp wide"><h3>🏆 Hall of Fame</h3>${HOF.map(h=>`<div class="kr"><span>🏆 ${esc(h.t)}</span><b class="w">${esc(h.w)}</b></div>`).join('')}<button class="ghost" data-v="f" style="margin-top:10px;width:100%;padding:10px">Open Hall of Fame</button></div></div></div></div>`;
$$('.gc').forEach(b=>b.onclick=()=>sel(+b.dataset.i));$$('.hm [data-v]').forEach(b=>b.onclick=()=>sel(b.dataset.v))}
const LB={n:'Toppliste',v:1,go:'',ctrl:'',stage:'',init(){lbr()},refresh(){lbr()},act(){},lock:()=>0};
function lbr(){const T=[['peak','Høyeste saldo'],['win','Største gevinst'],['mult','Høyeste multiplikator']],a=board(LT),mi=a.findIndex(x=>x.name==NAME),top=a.slice(0,10),mx=Math.max(1,...top.map(x=>+x.v||0)),live=NET===1;
 const pod=[1,0,2].map(i=>{const r=top[i];if(!r)return `<div class="lb-pod empty lb-p${i+1}">${i+1}</div>`;return `<div class="lb-pod lb-p${i+1}${r.name==NAME?' me':''}"><div class="lb-medal">${['🥇','🥈','🥉'][i]}</div><div class="lb-pn">${TTL(r.name)}${esc(r.name)}</div><div class="lb-pv">${FM[LT](r.v)}</div></div>`}).join('');
 const rowOf=(x,i,d)=>`<div class="lb-row${x.name==NAME?' me':''}" style="animation-delay:${d}ms"><span class="lb-rk">${i+1}</span><div class="lb-rn">${TTL(x.name)}${esc(x.name)}</div><div class="lb-bar"><i style="width:${((+x.v||0)/mx*100).toFixed(1)}%"></i></div><b class="lb-rv">${FM[LT](x.v)}</b></div>`;
 const rows=top.slice(3).map((x,j)=>rowOf(x,j+3,j*40)).join('')+(mi>=10?rowOf(a[mi],mi,400):'');
 $('#stage').innerHTML=`<div class="lb">
  <div class="lb-head"><div><h2>Toppliste</h2><small>${live?(BD.players||0)+' spillere på serveren':'Lokal toppliste – kjør serveren for å dele'}</small></div><span class="lb-live${live?' on':''}">${live?'● LIVE':'○ LOKAL'}</span></div>
  <div class="row seg wrap lb-tabs" id="lt">${T.map(t=>`<button data-k="${t[0]}"${t[0]==LT?' class="on"':''}>${t[1]}</button>`).join('')}</div>
  <div class="lb-podium">${pod}</div>
  <div class="lb-list">${rows||'<div class="stats">Ingen spillere ennå</div>'}</div>
  <div class="kp lb-name"><label>Ditt spillernavn</label><input type="text" id="nm" maxlength="20" value="${esc(NAME)}"><div class="l" style="margin-top:8px;font-weight:700">${esc(NMSG)}</div></div></div>`;
 $('#nm').onchange=async e=>{const n=cl(e.target.value);if(!n||n==NAME){NMSG='';return lbr()}clearTimeout(PU);
 if(NET===1){try{await api('/api/score',{method:'POST',headers:JH,body:sc({name:n,old:NAME,evs:EVQ.splice(0)})})}catch(x){NMSG='Kunne ikke bytte til «'+n+'» – navnet er opptatt eller serveren svarer ikke.';return lbr()}}
 NAME=n;NMSG='';try{localStorage.setItem('fs_name',NAME)}catch(x){}await pull();lbr()};
 $$('#lt button').forEach(b=>b.onclick=()=>{LT=b.dataset.k;lbr()})}
const PKV={n:'Poker',v:1,go:'',ctrl:'',stage:'',init(){PSJ='';pkLoad()},lock:()=>0};
let PS=null,PSJ='',PKERR='',PKOFF=0;
const POS={1:[[50,86]],2:[[50,86],[50,12]],3:[[50,86],[10,45],[90,45]],4:[[50,86],[8,48],[50,12],[92,48]],5:[[50,86],[9,62],[24,14],[76,14],[91,62]],6:[[50,86],[10,70],[8,30],[50,8],[92,30],[90,70]],7:[[50,86],[14,74],[4,46],[30,10],[70,10],[96,46],[86,74]],8:[[50,86],[18,78],[4,50],[16,20],[50,8],[84,20],[96,50],[82,78]]};
const fc=n=>Math.round(n).toLocaleString('en-US');
const cardH=c=>`<div class="pc${c.red?' red':''}"><b>${c.r}</b><i>${c.s}</i></div>`;
function pkCredit(j){
 if(j.status!='finished'||typeof j.tid!='number')return;
 let last=0;try{last=+localStorage.getItem('fs_pk_tid')||0}catch(e){}
 if(j.tid<=last)return;
 if(j.joined){const d=(j.myNet||0)+(j.myBonus||0);bal=Math.max(0,bal+d);setBal()}
 try{localStorage.setItem('fs_pk_tid',j.tid)}catch(e){}
}
const pkNow=()=>Date.now()/1000-PKOFF;
const pkSet=j=>{if(!j||!j.players)return;PKOFF=Date.now()/1000-j.now;const {now,...rest}=j;const s=JSON.stringify(rest);if(s===PSJ)return;PSJ=s;PS=j;pkCredit(j);try{localStorage.setItem('fs_pk_in',j.joined&&j.status!='finished'?'1':'0')}catch(e){}pkDraw()};
async function pkLoad(){if(cur!==PKV)return;try{pkSet(await (await fetch('/api/poker?id='+encodeURIComponent(ID))).json())}catch(e){if(cur===PKV)$('#stage').innerHTML='<div class="pk-err">No connection to the server – poker needs the server running</div>'}}
async function pkPost(a,x){try{const j=await (await fetch('/api/poker',{method:'POST',headers:JH,body:JSON.stringify(Object.assign({id:ID,name:NAME,a},x||{}))})).json();PKERR=j.err||'';PSJ='';pkSet(j)}catch(e){PKERR='Could not reach the server';pkDraw()}}
function pkSeat(p,q){
 const cs=p.cards?p.cards.map(cardH).join(''):(p.hid?'<div class="pc back"></div><div class="pc back"></div>':'');
 const k=['pk-seat'];if(p.me)k.push('me');if(p.turn)k.push('turn');if(p.gain)k.push('win');if(p.f||p.place)k.push('dim');
 const st=p.place?`OUT · #${p.place}`:(p.allin?'ALL-IN · ':'')+fc(p.stack)+' kr';
 return `<div class="${k.join(' ')}" style="left:${q[0]}%;top:${q[1]}%">
  ${p.gain?`<div class="pk-gain">+${fc(p.gain)}</div>`:''}
  <div class="pk-cards">${cs}</div>
  <div class="pk-name">${p.host?'👑 ':''}${esc(p.name)}${p.tag?` <span class="tg">${p.tag}</span>`:''}</div>
  <div class="pk-stack">${st}</div>
  ${p.bet?`<div class="pk-bet">${fc(p.bet)}</div>`:''}
 </div>`;
}
function pkActions(j){
 const need=j.need,cap=j.myStack+j.myBet,canRaise=cap>j.cur;
 return `<div class="pk-info">Your turn · <span id="pkt">…</span></div>
 <div class="pk-acts"><button class="b-fold" id="pf">Fold</button><button class="b-call" id="pc">${need>0?'Call '+fc(need):'Check'}</button><button class="b-allin" id="pa">All-in ${fc(cap)}</button></div>
 ${canRaise?`<div class="pk-raise"><div class="pk-q"><button data-q="min">Min</button><button data-q="half">½ pot</button><button data-q="pot">Pot</button><button data-q="all">All-in</button></div>
 <div class="pk-rr"><input type="range" id="prs" value="${j.minTo}"><input type="text" id="pr" value="${j.minTo}"><button class="b-raise" id="pr2">Raise to</button></div></div>`:''}`;
}
function pkDraw(){
 if(cur!==PKV||!PS)return;const j=PS,n=j.players.length,mi=j.players.findIndex(p=>p.me),base=mi<0?0:mi,pos=POS[n]||POS[5];
 const seats=j.players.map((p,i)=>pkSeat(p,pos[(i-base+n)%n])).join('');
 const board=[0,1,2,3,4].map(i=>j.board[i]?cardH(j.board[i]):'<div class="pc empty"></div>').join('');
 const err=PKERR?`<div class="pk-err">${esc(PKERR)}</div>`:'';
 const msg=(j.timeup&&j.status=='playing')?'Time is up – the last hand is being played':j.msg;
 const turnP=j.players.find(p=>p.turn);
 let ctl='';
 if(j.status=='lobby'){
  ctl=`<div class="pk-acts">${j.joined?'<button class="b-ghost" id="pl">Leave</button>':`<button class="b-call" id="pj" ${n>=j.max?'disabled':''}>${n>=j.max?'Tournament full':'Join tournament'}</button>`}${j.isHost?`<button class="b-raise" id="ps" ${n<j.min?'disabled':''}>Start tournament</button>`:''}</div>
  <div class="pk-info">${n<j.min?`Waiting for at least ${j.min} players…`:(j.isHost?'Enough players – you can start now.':'Waiting for the host to start.')}</div>
  <div class="pk-info">Buy-in ${fc(j.start)} kr · ${j.min}–${j.max} players · 20 minutes · blinds ${j.sb}/${j.bb}</div>
  <div class="pk-info">Top player bonus: 2 players 10,000 kr · 3 players 15,000 kr · 4 players 40,000 kr · 5 players 50,000 kr · 6 players 60,000 kr · 7 players 70,000 kr · 8 players 80,000 kr</div>`;
 }else if(j.status=='playing'&&j.toMe){ctl=pkActions(j)}
 else if(j.status=='playing'){ctl=`<div class="pk-info">${j.done?'Next hand starts in a few seconds':(turnP?'Waiting for '+esc(turnP.name)+'…':'')}</div>`}
 if(j.status=='playing'&&j.canVote)ctl+=`<div class="pk-acts"><button class="b-ghost" id="pv">${j.myVote?'Cancel end vote':'Vote to end early'}</button></div><div class="pk-info">${j.votes}/${j.alive} still in the game voted to end early</div>`;
 let over='';
 if(j.status=='finished'&&j.final){
  over=`<div class="pk-over"><div class="pk-card"><h2>Tournament over</h2><div class="pk-trophy">🏆</div><div class="pk-win">${esc(j.winner)}</div><div class="pk-info">Bonus: <b>${fc(j.bonus)} kr</b></div>
  <table class="pk-lb"><tr><th>#</th><th>Player</th><th>Stack</th><th>Net</th><th>Won in pots</th></tr>${j.final.map(r=>`<tr class="${r.place==1?'gold':''}"><td>${r.place}</td><td>${esc(r.name)}</td><td>${fc(r.stack)}</td><td class="${r.net>=0?'pos':'neg'}">${r.net>=0?'+':''}${fc(r.net)}</td><td>${fc(r.won)}</td></tr>`).join('')}</table>
  ${j.joined?`<div class="pk-info">Added to your balance: <b>${(j.myNet+j.myBonus>=0?'+':'')}${fc(j.myNet+j.myBonus)} kr</b></div>`:''}${j.isHost?'<button class="b-raise" id="pn">New tournament</button>':'<div class="pk-info">Waiting for the host to start a new tournament</div>'}</div></div>`;
 }
 $('#stage').innerHTML=`<div class="pk">
  <div class="pk-top"><span>♠ Texas Hold'em Tournament</span><span>Blinds ${j.sb}/${j.bb}</span><span>Time left <b id="pkT">--:--</b></span></div>
  ${err}
  <div class="pk-felt"><div class="pk-center"><div class="pk-board">${board}</div>${j.status=='lobby'?'':`<div class="pk-pot">Pot ${fc(j.pot)} kr</div>`}<div class="pk-msg">${esc(msg)}</div></div>${seats}</div>
  <div class="pk-bar">${ctl}</div>${over}</div>`;
 const on=(i,f)=>{const e=$(i);if(e)e.onclick=f};
 on('#pj',()=>pkPost('join'));on('#pl',()=>pkPost('leave'));on('#ps',()=>pkPost('start'));on('#pn',()=>pkPost('newt'));
 on('#pf',()=>pkPost('fold'));on('#pv',()=>pkPost('vote'));on('#pc',()=>pkPost('call'));on('#pa',()=>pkPost('allin'));
 const rs=$('#prs'),ri=$('#pr');
 if(rs&&ri){
  const cap=j.myStack+j.myBet,lo=Math.min(j.minTo,cap);
  const set=v=>{v=Math.max(lo,Math.min(cap,Math.round(+v)||lo));rs.value=v;ri.value=v};
  rs.min=lo;rs.max=cap;rs.oninput=()=>set(rs.value);ri.oninput=()=>set(ri.value);
  document.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{const q=b.dataset.q;set(q=='min'?j.minTo:q=='all'?cap:q=='pot'?j.cur+j.pot:j.cur+Math.round(j.pot/2))});
  on('#pr2',()=>pkPost('raise',{amt:ri.value}));
 }
}
setInterval(()=>{if(!PS||cur!==PKV)return;const t=$('#pkt');if(t&&PS.dl)t.textContent=Math.max(0,Math.ceil(PS.dl-pkNow()))+'s';
 const T=$('#pkT');if(T&&PS.endAt){const r=Math.max(0,Math.ceil(PS.endAt-pkNow()));T.textContent=String(Math.floor(r/60)).padStart(2,'0')+':'+String(r%60).padStart(2,'0')}},250);
setInterval(()=>{if(cur===PKV)pkLoad()},1000);
let HFK=[];
const HF={n:'Hall of Fame',v:1,go:'',ctrl:'',stage:'',init(){hfIntro()},lock:()=>0};
function hfIntro(skip){
 HFK.forEach(f=>f());HFK=[];
 cleanup=()=>{HFK.forEach(f=>f());HFK=[]};
 const word='HALL OF FAME'.split('').map((c,i)=>`<span style="animation-delay:${(.08*i+.2).toFixed(2)}s">${c==' '?'&nbsp;':c}</span>`).join('');
 const cards=HOF.map((h,i)=>`<div class="hf-card" style="animation-delay:${(.15*i+.2).toFixed(2)}s"><div class="hf-medal">${['🥇','🥈','🥉'][i]||'🏅'}</div><div class="hf-name">${esc(h.w)}</div><div class="hf-t">${esc(h.t)}</div>${h.u?`<div class="hf-u">${esc(h.u)}</div>`:''}<div class="hf-tag">CHAMPION</div></div>`).join('')||'<div class="stats">No champions yet</div>';
 $('#stage').innerHTML=`<div class="hf">
  <canvas class="hf-cv" id="hfc"></canvas>
  <div class="hf-intro" id="hfi">
    <div class="hf-spot"></div>
    <div class="hf-title">${word}</div>
    <div class="hf-trophy">🏆</div>
    <div class="hf-sub">Legends of Casino Von-Grovenfelt</div>
    <button class="ghost hf-skip" id="hfs">Skip intro</button>
  </div>
  <div class="hf-list" id="hfl" style="display:none"><h2 class="hf-h">HALL OF FAME</h2><div class="hf-grid">${cards}</div></div>
 </div>`;
 const show=()=>{HFK.forEach(f=>f());HFK=[];const i=$('#hfi'),l=$('#hfl');if(i)i.style.display='none';if(l)l.style.display='block'};
 $('#hfs').onclick=show;
 if(skip){show();return}
 hfConfetti();
 const id=setTimeout(show,3800);HFK.push(()=>clearTimeout(id));
}
function hfConfetti(){
 const c=$('#hfc');if(!c)return;const x=c.getContext('2d');
 const W=c.width=c.clientWidth||640,H=c.height=c.clientHeight||420;
 const P=Array.from({length:150},()=>({x:W/2,y:H*.42,vx:(Math.random()-.5)*16,vy:-Math.random()*13-4,r:Math.random()*360,vr:(Math.random()-.5)*20,c:['#ffe27a','#3df5b0','#ff4d6d','#7aa2ff','#ffffff','#c58bff'][Math.random()*6|0],s:5+Math.random()*6}));
 const t0=performance.now();let raf;
 const f=now=>{x.clearRect(0,0,W,H);
  P.forEach(q=>{q.vy+=.34;q.x+=q.vx;q.y+=q.vy;q.vx*=.99;q.r+=q.vr;x.save();x.translate(q.x,q.y);x.rotate(q.r*Math.PI/180);x.fillStyle=q.c;x.fillRect(-q.s/2,-q.s/2,q.s,q.s*.6);x.restore()});
  if(now-t0<3400)raf=requestAnimationFrame(f);else x.clearRect(0,0,W,H)};
 raf=requestAnimationFrame(f);HFK.push(()=>cancelAnimationFrame(raf));
}
const VIEWS={h:HM,d:DB,l:LB,p:PKV,f:HF,u:PF};

games.forEach((g,i)=>{const b=document.createElement('button');b.textContent=g.i+' '+g.n;b.onclick=()=>sel(i);$('#nav').append(b)});
function sel(k){if(cur&&cur.lock()){return msg('Fullfør runden først','l')}
cleanup();cleanup=()=>{};cur=VIEWS[k]||games[k];$('main').className=cur.home?'home v':cur.v?'v':'';$('#stage').className='stage'+(cur.v?' d':'');$('#ctrl').innerHTML=cur.ctrl;$('#stage').innerHTML='<div id="hist"></div>'+(cur.n=='Slots'||cur.v?'':'<div class="gm-head"><span class="gm-ic">'+cur.i+'</span><span>'+cur.n+'</span><span class="gm-ic">'+cur.i+'</span></div>')+cur.stage;
{const gi=games.indexOf(cur),st=$('#stage');if(gi>=0&&GCOL[gi]&&st){const [a,b]=GCOL[gi].split(',');st.style.setProperty('--gA',a);st.style.setProperty('--gB',b)}}
const g=$('#go');g.textContent=cur.go;g.disabled=false;msg('');cur.init();$$('nav button').forEach((b,i)=>b.classList.toggle('on',i==k));$$('.sb').forEach(b=>b.classList.toggle('on',VIEWS[b.dataset.v]===cur))}
$('#rst').onclick=()=>{let inT=false;try{inT=localStorage.getItem('fs_pk_in')==='1'}catch(e){}if(inT){alert('Du kan ikke nullstille saldoen mens du er med i en turnering.');return}if(cur.lock())return msg('Fullfør runden først','l');bal=1000;prof=0;setBal();ST.cur=fresh();ST.hist=[1000];ST.g={};saveSt();if(cur.dash)dash();$('#prof').textContent='';msg('Saldo nullstilt')};
addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;const t=document.activeElement&&document.activeElement.tagName;if(t=='INPUT'||t=='TEXTAREA')return;
 if(e.key=='r'||e.key=='R'){$('#rst').click();return}
 if(e.key==' '&&cur&&(cur.n=='Kyllingveien'||cur.n=='Skyhopp')){e.preventDefault();if(document.activeElement&&document.activeElement.blur)document.activeElement.blur();const h=$('#hop');if(h&&!h.disabled)h.click()}});
$('#go').onclick=()=>cur.act();$$('.sb').forEach(b=>b.onclick=()=>sel(b.dataset.v));$('.logo').onclick=()=>sel('h');
$$('[data-f]').forEach(b=>b.onclick=()=>{const f=+b.dataset.f,v=num('#bet')||0;$('#bet').value=(f?Math.max(.01,v*f):Math.floor(bal*100)/100).toFixed(2)});
const V=(lo,la)=>{lo*=Math.PI/180;la*=Math.PI/180;return[Math.cos(la)*Math.sin(lo),Math.sin(la),Math.cos(la)*Math.cos(lo)]};
const LAND=[
[[-168,66],[-140,70],[-95,72],[-80,73],[-62,60],[-55,50],[-67,44],[-76,35],[-81,25],[-97,26],[-97,18],[-87,21],[-83,10],[-78,8],[-92,15],[-105,20],[-110,24],[-118,32],[-124,40],[-125,49],[-135,58],[-150,60],[-165,60]],
[[-55,60],[-45,60],[-20,70],[-20,82],[-60,82],[-70,76]],
[[-78,8],[-62,11],[-50,0],[-35,-6],[-40,-22],[-48,-28],[-58,-38],[-65,-42],[-68,-52],[-74,-50],[-73,-37],[-71,-20],[-81,-6],[-80,2]],
[[-10,36],[-9,43],[-1,46],[-4,48],[2,51],[8,54],[10,58],[5,62],[14,68],[25,71],[40,68],[60,70],[80,73],[110,77],[140,72],[170,70],[180,66],[160,60],[155,52],[142,46],[135,35],[128,38],[122,40],[121,30],[110,20],[106,10],[100,2],[98,16],[92,22],[80,10],[73,17],[67,25],[57,25],[56,18],[44,12],[40,20],[35,28],[34,31],[36,36],[27,37],[26,40],[20,40],[14,38],[8,44],[3,43],[-5,36]],
[[-17,21],[-10,30],[-6,36],[10,37],[11,33],[32,31],[34,28],[43,12],[51,12],[40,-3],[40,-15],[33,-26],[20,-35],[18,-32],[12,-17],[9,-1],[8,4],[-8,4],[-17,14]],
[[114,-22],[122,-18],[131,-12],[142,-11],[146,-19],[153,-26],[150,-37],[140,-38],[130,-32],[115,-34]],
[[-5,50],[2,51],[0,58],[-6,58]],[[130,32],[141,36],[142,44],[140,41],[135,34]]];
const CT=[['Oslo',10.7,59.9],['London',-.1,51.5],['New York',-74,40.7],['Los Angeles',-118,34],['São Paulo',-46.6,-23.5],['Lagos',3.4,6.5],['Cape Town',18.4,-33.9],['Dubai',55.3,25.2],['Mumbai',72.8,19],['Tokyo',139.7,35.7],['Sydney',151.2,-33.9],['Singapore',103.8,1.35],['Berlin',13.4,52.5],['Toronto',-79.4,43.7],['Mexico City',-99.1,19.4],['Seoul',127,37.6]].map(c=>({n:c[0],v:V(c[1],c[2])}));
const inP=(x,y,p)=>{let c=0;for(let i=0,j=p.length-1;i<p.length;j=i++){const[a,b]=p[i],[d,e]=p[j];if((b>y)!=(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
const dots=[];for(let la=-80;la<=80;la+=2.6){const st=2.6/Math.cos(la*Math.PI/180);for(let lo=-180;lo<180;lo+=st)if(LAND.some(p=>inP(lo,la,p)))dots.push(V(lo,la))}
const gc=$('#globe'),gx=gc.getContext('2d'),TC=Math.cos(.38),TS=Math.sin(.38);let GW,GH,R,rot=0,arcs=[];
const P=(v,k=1)=>{const c=Math.cos(rot),s=Math.sin(rot),x=v[0]*c-v[2]*s,z=v[0]*s+v[2]*c;return[GW/2+x*k*R,GH/2-(v[1]*TC-z*TS)*k*R,v[1]*TS+z*TC]};
const sl=(a,b,t)=>{const w=Math.acos(Math.min(1,a[0]*b[0]+a[1]*b[1]+a[2]*b[2]))||1e-6,s=Math.sin(w),p=Math.sin((1-t)*w)/s,q=Math.sin(t*w)/s;return[p*a[0]+q*b[0],p*a[1]+q*b[1],p*a[2]+q*b[2]]};
function rs(){const d=Math.min(2,devicePixelRatio||1);GW=innerWidth;GH=innerHeight;gc.width=GW*d;gc.height=GH*d;gx.setTransform(d,0,0,d,0,0);R=Math.min(GW,GH)*.42}
function ping(w){const a=CT[Math.random()*16|0];let b;do b=CT[Math.random()*16|0];while(b==a);
arcs.push({a:a.v,b:b.v,t:0,c:w===undefined?['#3df5b0','#7aa2ff','#c58bff'][Math.random()*3|0]:w?'#3df5b0':'#ff4d6d'});
$('#live').textContent='● LIVE  '+a.n+' → '+b.n+'  ·  '+Math.ceil(Math.random()*500)+' kr'}
function gl(){gx.clearRect(0,0,GW,GH);rot+=.0018;const cx=GW/2,cy=GH/2;
let g=gx.createRadialGradient(cx,cy,R*.9,cx,cy,R*1.3);g.addColorStop(0,'rgba(80,110,255,.25)');g.addColorStop(1,'rgba(80,110,255,0)');gx.fillStyle=g;gx.fillRect(0,0,GW,GH);
g=gx.createRadialGradient(cx-R*.3,cy-R*.3,R*.1,cx,cy,R);g.addColorStop(0,'#0f1836');g.addColorStop(1,'#04060c');gx.fillStyle=g;gx.beginPath();gx.arc(cx,cy,R,0,7);gx.fill();
for(const d of dots){const p=P(d);if(p[2]>0){gx.fillStyle=`rgba(125,155,255,${.12+p[2]*.55})`;gx.fillRect(p[0],p[1],1.6,1.6)}}
for(const c of CT){const p=P(c.v);if(p[2]>0){gx.fillStyle='#8fffd6';gx.fillRect(p[0]-1.5,p[1]-1.5,3,3)}}
gx.lineWidth=2;arcs=arcs.filter(a=>{a.t+=.011;const h=Math.min(1,a.t),t0=Math.max(0,a.t-.45);let pr=null;
for(let i=0;i<=18;i++){const tt=t0+(h-t0)*i/18,p=P(sl(a.a,a.b,tt),1+.3*Math.sin(Math.PI*tt));if(pr&&p[2]>0&&pr[2]>0){gx.strokeStyle=a.c;gx.globalAlpha=i/18;gx.beginPath();gx.moveTo(pr[0],pr[1]);gx.lineTo(p[0],p[1]);gx.stroke()}pr=p}
const e=P(a.b);if(a.t>=1&&e[2]>0){const q=a.t-1;gx.strokeStyle=a.c;gx.globalAlpha=Math.max(0,1-q*3);gx.beginPath();gx.arc(e[0],e[1],q*60,0,7);gx.stroke()}gx.globalAlpha=1;return a.t<1.35});
requestAnimationFrame(gl)}
addEventListener('resize',()=>{rs();$('#dc')&&chart()});rs();gl();setInterval(()=>ping(),1100);
setBal();sel('h');pull();setInterval(pull,3000);
</script>
<div style="text-align:center;padding:18px 12px 26px;font-size:13px;color:#9a8f7a;position:relative;z-index:1">Ved dårlige bruker opplevelser kontakt pathelm10@gmail.com eller ta kontakt på Teams.</div>
</body>
</html>
'''

LOCK = threading.Lock()
BOARD = {"peak": {}, "win": {}, "mult": {}, "feed": [], "own": {}, "ban": {}, "title": {}, "seen": {}, "grant": {}, "epoch": 0}
MAX_PLAYERS = 500
FEED_MAX = 30
ADMIN_PW = os.environ.get("ADMIN_PASSWORD", "")  # settes i miljøvariabel, ikke i koden


def base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


DATA = os.path.join(os.environ.get("DATA_DIR") or base_dir(), "fakestake_toppliste.json")


def load():
    try:
        with open(DATA, encoding="utf-8") as f:
            d = json.load(f)
        for k in ("peak", "win", "mult"):
            BOARD[k] = {str(n): float(v) for n, v in d.get(k, {}).items()}
        BOARD["own"] = {str(n): str(i) for n, i in d.get("own", {}).items()}
        BOARD["ban"] = {str(i): str(n) for i, n in d.get("ban", {}).items()}
        BOARD["title"] = {str(n): clean(t) for n, t in d.get("title", {}).items() if clean(t)}
        BOARD["epoch"] = int(d.get("epoch", 0))
        BOARD["grant"] = {str(p): [g for g in v if isinstance(g, dict)] for p, v in d.get("grant", {}).items() if isinstance(v, list)}
        BOARD["feed"] = [f for f in d.get("feed", []) if isinstance(f, dict)][-FEED_MAX:]
    except Exception:
        pass


def save():
    try:
        with open(DATA, "w", encoding="utf-8") as f:
            json.dump({k: BOARD[k] for k in ("peak", "win", "mult", "feed", "own", "ban", "title", "grant", "epoch")}, f, ensure_ascii=False)
    except OSError:
        pass


def num(x, hi):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if 0 <= x <= hi else None  # NaN og uendelig havner her


def snum(x, hi):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if abs(x) <= hi else None  # tillater negative tall (tap)


def clean(s):
    return re.sub(r"\s+", " ", str(s)).strip()[:20]


def update(d):
    """Returnerer HTTP-status. Hvert navn eies av én klient-id, så ingen kan overskrive andres plass."""
    name = clean(d.get("name", ""))
    pid = str(d.get("id", ""))[:64]
    vals = {}
    for k, hi in (("peak", 1e9), ("win", 1e9), ("mult", 1e6)):
        v = num(d.get(k), hi)
        if v is not None:
            vals[k] = v
    if not name or len(pid) < 8 or not vals:
        return 400
    old = clean(d.get("old", ""))
    with LOCK:
        if pid in BOARD["ban"]:
            return 403
        own = BOARD["own"]
        if own.get(name, pid) != pid:
            return 409  # navnet er tatt av noen andre
        if old and old != name and own.get(old) == pid:  # navnebytte: fjern gammelt navn
            for k in ("peak", "win", "mult"):
                BOARD[k].pop(old, None)
            del own[old]
            if old in BOARD["title"]:
                BOARD["title"][name] = BOARD["title"].pop(old)
            for f in BOARD["feed"]:
                if f.get("name") == old:
                    f["name"] = name
        if name not in BOARD["peak"] and len(BOARD["peak"]) >= MAX_PLAYERS:
            return 400
        own[name] = pid
        for k, v in vals.items():
            if v > BOARD[k].get(name, 0):
                BOARD[k][name] = round(v, 2)
        BOARD["peak"].setdefault(name, 0)
        evs = d.get("evs")
        if isinstance(evs, list):
            for ev in evs[:10]:
                if not isinstance(ev, dict):
                    continue
                n, m = snum(ev.get("n"), 1e9), num(ev.get("m"), 1e6)
                if n is not None and m is not None and n != 0:
                    BOARD["feed"].append({"name": name, "g": clean(ev.get("g", "")),
                                          "n": round(n, 2), "m": round(m, 2), "t": time.time()})
            del BOARD["feed"][:-FEED_MAX]
        save()
    return 200


PK_SB, PK_BB, PK_START, PK_MIN, PK_MAX, PK_TIME = 10, 20, 1000, 2, 8, 45
PK_LEN = 20 * 60
PK_BONUS = {2: 10000, 3: 15000, 4: 40000, 5: 50000, 6: 60000, 7: 70000, 8: 80000}
PK_NAMES = ["High card", "One pair", "Two pair", "Three of a kind", "Straight", "Flush", "Full house", "Four of a kind", "Straight flush"]
PK_SUIT = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
PK_RANK = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "T": 10, "J": 11, "Q": 12, "K": 13, "A": 14}
PK_RNAME = {v: k for k, v in PK_RANK.items()}
PK = {"status": "lobby", "players": [], "host": None, "h": None, "hands": 0, "msg": "", "winner": None,
      "end_at": 0, "timeup": False, "final": None, "bonus": 0, "tid": 0, "wid": None, "votes": []}


def pk_co(c):
    return {"r": PK_RNAME[c[0]], "s": PK_SUIT[c[1]], "red": c[1] in "hd"}


def pk_deck():
    d = [(r, s) for r in range(2, 15) for s in "shdc"]
    random.shuffle(d)
    return d


def pk_rank5(cs):
    rs = sorted((c[0] for c in cs), reverse=True)
    flush = len({c[1] for c in cs}) == 1
    uniq = sorted(set(rs), reverse=True)
    sh = None
    if len(uniq) == 5:
        if uniq[0] - uniq[4] == 4:
            sh = uniq[0]
        elif uniq == [14, 5, 4, 3, 2]:
            sh = 5
    cnt = collections.Counter(rs)
    groups = sorted(cnt.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    pat = [k for _, k in groups]
    order = tuple(r for r, _ in groups)
    if sh and flush:
        return (8, sh)
    if pat == [4, 1]:
        return (7,) + order
    if pat == [3, 2]:
        return (6,) + order
    if flush:
        return (5,) + tuple(rs)
    if sh:
        return (4, sh)
    if pat == [3, 1, 1]:
        return (3,) + order
    if pat == [2, 2, 1]:
        return (2,) + order
    if pat == [2, 1, 1, 1]:
        return (1,) + order
    return (0,) + tuple(rs)


def pk_best(cs):
    return max(pk_rank5(c) for c in itertools.combinations(cs, 5))


def pk_p(pid):
    return next((p for p in PK["players"] if p["id"] == pid), None)


def pk_put(h, pid, amt):
    sp = pk_p(pid)
    amt = max(0, min(int(amt), sp["stack"]))
    sp["stack"] -= amt
    hp = h["pl"][pid]
    hp["bet"] += amt
    hp["tot"] += amt
    if sp["stack"] == 0:
        hp["allin"] = True
    return amt


def pk_new_hand():
    alive = [p["id"] for p in PK["players"] if p["stack"] > 0]
    n = len(alive)
    PK["hands"] += 1
    d = (PK["hands"] - 1) % n
    if n == 2:
        isb, ibb = d, (d + 1) % 2
    else:
        isb, ibb = (d + 1) % n, (d + 2) % n
    seats = alive
    h = {"seats": seats, "d": d, "dealer": seats[d], "sb": seats[isb], "bb": seats[ibb],
         "st": "pre", "board": [], "deck": pk_deck(), "cur": 0, "minr": PK_BB, "to": None,
         "dl": 0, "ptr": ibb, "done": False, "end": 0, "sd": False, "res": "", "pots": None, "win": {},
         "pl": {pid: {"hole": [], "bet": 0, "tot": 0, "f": False, "a": False, "allin": False} for pid in seats}}
    for pid in seats:
        h["pl"][pid]["hole"] = [h["deck"].pop(), h["deck"].pop()]
    pk_put(h, h["sb"], PK_SB)
    pk_put(h, h["bb"], PK_BB)
    h["cur"] = max(h["pl"][h["sb"]]["bet"], h["pl"][h["bb"]]["bet"])
    PK["h"] = h
    PK["msg"] = f"Hand {PK['hands']} – blinds {PK_SB}/{PK_BB}"
    pk_advance(h)


def pk_next(h, pend):
    n = len(h["seats"])
    for k in range(1, n + 1):
        i = (h["ptr"] + k) % n
        if h["seats"][i] in pend:
            h["ptr"] = i
            h["to"] = h["seats"][i]
            h["dl"] = time.time() + PK_TIME
            return


def pk_advance(h):
    pl, seats = h["pl"], h["seats"]
    live = [x for x in seats if not pl[x]["f"]]
    if len(live) == 1:
        return pk_award(h, live[0])
    able = [x for x in live if not pl[x]["allin"]]
    pend = [x for x in able if not pl[x]["a"] or pl[x]["bet"] < h["cur"]]
    if pend:
        return pk_next(h, pend)
    if h["st"] == "river" or len(able) <= 1:
        while len(h["board"]) < 5:
            h["board"].append(h["deck"].pop())
        return pk_showdown(h, live)
    if h["st"] == "pre":
        h["board"] += [h["deck"].pop() for _ in range(3)]
        h["st"] = "flop"
    else:
        h["board"].append(h["deck"].pop())
        h["st"] = "turn" if h["st"] == "flop" else "river"
    for x in seats:
        pl[x]["bet"] = 0
        pl[x]["a"] = False
    h["cur"] = 0
    h["minr"] = PK_BB
    h["ptr"] = h["d"]
    return pk_next(h, able)


def pk_apply(h, pid, a, amt):
    if h["done"] or h["to"] != pid:
        return "Not your turn"
    pl, seats = h["pl"], h["seats"]
    me, sp = pl[pid], pk_p(pid)
    need = h["cur"] - me["bet"]
    cap = me["bet"] + sp["stack"]
    if a == "fold":
        me["f"] = True
    elif a == "call":
        pk_put(h, pid, need)
    elif a in ("raise", "allin"):
        if a == "allin":
            target = cap
        else:
            try:
                target = int(float(amt))
            except (TypeError, ValueError):
                return "Invalid amount"
            if target >= cap:
                target = cap
        if a == "raise" and target <= h["cur"] and cap > h["cur"]:
            return f"Raise must go above {h['cur']}"
        if target <= h["cur"]:
            pk_put(h, pid, need)
        else:
            if target < cap and target - h["cur"] < h["minr"]:
                return f"Minimum raise is to {h['cur'] + h['minr']}"
            pk_put(h, pid, target - me["bet"])
            inc = target - h["cur"]
            if inc >= h["minr"]:
                h["minr"] = inc
            h["cur"] = target
            for x in seats:
                if x != pid and not pl[x]["f"] and not pl[x]["allin"]:
                    pl[x]["a"] = False
    else:
        return "Unknown action"
    me["a"] = True
    h["to"] = None
    pk_advance(h)
    return None


def pk_award(h, winner):
    total = sum(v["tot"] for v in h["pl"].values())
    h["res"] = f"{pk_p(winner)['name']} wins {total} kr (everyone else folded)"
    pk_end(h, {winner: total})


def pk_showdown(h, live):
    pl, seats = h["pl"], h["seats"]
    tots = {x: pl[x]["tot"] for x in seats}
    pots, prev = [], 0
    for L in sorted({t for t in tots.values() if t > 0}):
        amt = sum(min(t, L) - min(t, prev) for t in tots.values())
        elig = [x for x in live if tots[x] >= L]
        if amt > 0:
            if elig:
                pots.append([amt, elig])
            elif pots:
                pots[-1][0] += amt
        prev = L
    score = {x: pk_best(pl[x]["hole"] + h["board"]) for x in live}
    win = {x: 0 for x in seats}
    info = []
    order = [seats[(h["d"] + k) % len(seats)] for k in range(1, len(seats) + 1)]
    for amt, elig in pots:
        best = max(score[x] for x in elig)
        ws = [x for x in elig if score[x] == best]
        share, rem = divmod(amt, len(ws))
        for x in ws:
            win[x] += share
        for x in order:
            if x in ws:
                win[x] += rem
                break
        hand = "Royal flush" if best == (8, 14) else PK_NAMES[best[0]]
        info.append({"amt": amt, "names": [pk_p(x)["name"] for x in ws], "hand": hand})
    h["sd"] = True
    h["res"] = "Showdown: " + "; ".join(f"{', '.join(i['names'])} wins {i['amt']} kr with {i['hand']}" for i in info)
    pk_end(h, win, info)


def pk_end(h, win, info=None):
    for x, v in win.items():
        if v:
            pk = pk_p(x)
            pk["stack"] += v
            pk["won"] += v
    h["win"] = win
    h["done"] = True
    h["end"] = time.time()
    h["to"] = None
    h["pots"] = info
    PK["msg"] = h["res"]
    alive = [p for p in PK["players"] if p["stack"] > 0]
    for p in PK["players"]:
        if p["stack"] == 0 and p["id"] in h["seats"] and p["place"] is None:
            p["place"] = len(alive) + 1
    if len(alive) == 1 or PK["timeup"]:
        pk_finish()


def pk_finish():
    ranked = sorted(PK["players"], key=lambda p: (-p["stack"], p["place"] or 99))
    for i, p in enumerate(ranked):
        p["place"] = i + 1
    PK["status"] = "finished"
    PK["tid"] += 1
    PK["wid"] = ranked[0]["id"]
    PK["winner"] = ranked[0]["name"]
    PK["bonus"] = PK_BONUS.get(len(PK["players"]), 0)
    PK["final"] = [{"name": p["name"], "stack": p["stack"], "net": p["stack"] - PK_START,
                    "won": p["won"], "place": p["place"]} for p in ranked]
    PK["msg"] = f"Time's up. {ranked[0]['name']} wins the tournament and a bonus of {PK['bonus']} kr!"


def pk_reset_players():
    for p in PK["players"]:
        p["stack"] = PK_START
        p["place"] = None
        p["won"] = 0


def pk_tick():
    if PK["status"] != "playing" or PK["h"] is None:
        return
    now = time.time()
    if now >= PK["end_at"]:
        PK["timeup"] = True
    h = PK["h"]
    if h["done"]:
        if PK["timeup"]:
            pk_finish()
        elif now - h["end"] > 6:
            pk_new_hand()
    elif h["to"] and now > h["dl"]:
        pid = h["to"]
        need = h["cur"] - h["pl"][pid]["bet"]
        pk_apply(h, pid, "call" if need <= 0 else "fold", None)


def pk_do(pid, name, a, amt):
    me = pk_p(pid)
    if me and name and name != me["name"] and not any(p["name"] == name for p in PK["players"]):
        me["name"] = name
    if a == "join":
        if PK["status"] != "lobby":
            return "The tournament is already running"
        if me:
            return ""
        if not name:
            return "Enter a name first"
        if len(PK["players"]) >= PK_MAX:
            return "The tournament is full"
        if any(p["name"] == name for p in PK["players"]):
            return "That name is already taken in this tournament"
        PK["players"].append({"id": pid, "name": name, "stack": PK_START, "place": None, "won": 0})
        if PK["host"] is None:
            PK["host"] = pid
        return ""
    if a == "leave":
        if PK["status"] != "lobby" or not me:
            return "You can't leave right now"
        PK["players"].remove(me)
        if PK["host"] == pid:
            PK["host"] = PK["players"][0]["id"] if PK["players"] else None
        return ""
    if a == "start":
        if PK["host"] != pid:
            return "Only the host can start"
        if PK["status"] != "lobby":
            return "The tournament is already running"
        if not PK_MIN <= len(PK["players"]) <= PK_MAX:
            return f"Needs {PK_MIN}–{PK_MAX} players"
        pk_reset_players()
        PK.update(status="playing", hands=0, winner=None, h=None, final=None, bonus=0,
                  timeup=False, end_at=time.time() + PK_LEN, votes=[])
        pk_new_hand()
        return ""
    if a == "newt":
        if PK["host"] != pid or PK["status"] != "finished":
            return "You can't start a new tournament right now"
        pk_reset_players()
        PK.update(status="lobby", h=None, winner=None, hands=0, final=None, bonus=0, timeup=False, votes=[],
                  msg="New tournament – the host starts when everyone is ready")
        return ""
    if a == "vote":
        if PK["status"] != "playing" or not me or me["stack"] <= 0:
            return "Only players still in the game can vote"
        if pid in PK["votes"]:
            PK["votes"].remove(pid)
        else:
            PK["votes"].append(pid)
        alive = [p["id"] for p in PK["players"] if p["stack"] > 0]
        if alive and all(x in PK["votes"] for x in alive):
            PK["timeup"] = True
            h = PK["h"]
            if h is not None and not h["done"]:
                for x in h["seats"]:
                    pk_p(x)["stack"] += h["pl"][x]["tot"]
                    h["pl"][x]["tot"] = 0
                h.update(done=True, end=time.time(), to=None, win={}, pots=None, sd=False,
                         res="Ended early by vote – bets in play were returned")
            pk_finish()
        return ""
    if a in ("fold", "call", "raise", "allin"):
        if PK["status"] != "playing" or PK["h"] is None:
            return "No hand in progress"
        return pk_apply(PK["h"], pid, a, amt) or ""
    return "Unknown action"


def pk_state(pid):
    h = PK["h"]
    me = pk_p(pid)
    hp_me = h["pl"].get(pid) if h else None
    rows = []
    for p in PK["players"]:
        hp = h["pl"].get(p["id"]) if h else None
        cards, hid = None, False
        if hp and hp["hole"]:
            if p["id"] == pid or (h["sd"] and not hp["f"]):
                cards = [pk_co(c) for c in hp["hole"]]
            elif not hp["f"] and not h["done"]:
                hid = True
        tags = []
        if h and p["id"] in h["pl"]:
            if p["id"] == h["dealer"]:
                tags.append("D")
            if p["id"] == h["sb"]:
                tags.append("SB")
            if p["id"] == h["bb"]:
                tags.append("BB")
        gain = h["win"].get(p["id"], 0) if h and h["done"] else 0
        rows.append({"name": p["name"], "stack": p["stack"], "host": p["id"] == PK["host"], "me": p["id"] == pid,
                     "place": p["place"], "won": p["won"], "net": p["stack"] - PK_START, "gain": gain,
                     "bet": hp["bet"] if hp else 0, "f": bool(hp and hp["f"]),
                     "allin": bool(hp and hp["allin"]), "tag": " ".join(tags),
                     "turn": bool(h and not h["done"] and h["to"] == p["id"]), "cards": cards, "hid": hid})
    return {"ok": True, "now": time.time(), "status": PK["status"], "joined": me is not None,
            "isHost": PK["host"] == pid, "min": PK_MIN, "max": PK_MAX, "start": PK_START,
            "sb": PK_SB, "bb": PK_BB, "players": rows, "msg": PK["msg"], "winner": PK["winner"],
            "err": "", "endAt": PK["end_at"], "timeup": PK["timeup"], "final": PK["final"],
            "bonus": PK["bonus"], "tid": PK["tid"],
            "votes": sum(1 for p in PK["players"] if p["stack"] > 0 and p["id"] in PK["votes"]),
            "alive": sum(1 for p in PK["players"] if p["stack"] > 0),
            "myVote": pid in PK["votes"], "canVote": bool(me and me["stack"] > 0 and PK["status"] == "playing"),
            "myNet": (me["stack"] - PK_START) if me else 0,
            "myBonus": PK["bonus"] if (PK["status"] == "finished" and PK["wid"] == pid) else 0,
            "st": h["st"] if h else "", "done": bool(h and h["done"]),
            "board": [pk_co(c) for c in h["board"]] if h else [],
            "pot": sum(v["tot"] for v in h["pl"].values()) if h else 0,
            "cur": h["cur"] if h else 0, "minTo": (h["cur"] + h["minr"]) if h else PK_BB,
            "toMe": bool(h and not h["done"] and h["to"] == pid),
            "need": (h["cur"] - hp_me["bet"]) if (hp_me and h and not h["done"]) else 0,
            "myStack": me["stack"] if me else 0, "myBet": hp_me["bet"] if hp_me else 0,
            "dl": h["dl"] if h else 0}


def snapshot():
    with LOCK:
        out = {k: [{"name": n, "v": v} for n, v in
                   sorted(BOARD[k].items(), key=lambda kv: -kv[1])[:50]]
               for k in ("peak", "win", "mult")}
        out["feed"] = BOARD["feed"][-12:][::-1]
        out["players"] = len(BOARD["peak"])
        out["titles"] = dict(BOARD["title"])
        out["epoch"] = BOARD["epoch"]
    return out


def mark_seen(pid):
    if len(pid) >= 8:
        with LOCK:
            BOARD["seen"][pid] = time.time()


def online_names():
    now = time.time()
    with LOCK:
        for pid in [p for p, t in BOARD["seen"].items() if now - t > 3600]:
            del BOARD["seen"][pid]
        rev = {i: n for n, i in BOARD["own"].items()}
        inpk = {p["id"] for p in PK["players"]}
        out = []
        for pid, t in BOARD["seen"].items():
            if now - t <= 120 and pid in rev:
                n = rev[pid]
                out.append({"name": n, "title": BOARD["title"].get(n, ""), "peak": BOARD["peak"].get(n, 0), "pk": pid in inpk})
    return sorted(out, key=lambda r: r["name"].lower())


def overview_locked():
    now = time.time()
    rev = {i: n for n, i in BOARD["own"].items()}
    online = {rev[p] for p, t in BOARD["seen"].items() if now - t <= 120 and p in rev}
    inpk = {p["id"] for p in PK["players"]}
    players = [{"name": n, "title": BOARD["title"].get(n, ""), "peak": BOARD["peak"].get(n, 0),
                "win": BOARD["win"].get(n, 0), "mult": BOARD["mult"].get(n, 0),
                "online": n in online, "pk": pid in inpk, "banned": pid in BOARD["ban"]}
               for n, pid in BOARD["own"].items()]
    players.sort(key=lambda r: (not r["online"], -r["peak"], r["name"].lower()))
    stats = {"players": len(BOARD["own"]), "online": len(online), "banned": len(BOARD["ban"]),
             "tid": PK["tid"], "pk": PK["status"], "pkn": len(PK["players"]), "feed": len(BOARD["feed"])}
    return {"stats": stats, "players": players,
            "banned": [{"name": n, "pid": p[:8]} for p, n in BOARD["ban"].items()],
            "feed": BOARD["feed"][-30:][::-1]}


def admin_call(d):
    if not ADMIN_PW:
        return 403, {"err": "Admin er ikke satt opp (ADMIN_PASSWORD mangler på serveren)"}
    if not hmac.compare_digest(str(d.get("pw", "")), ADMIN_PW):
        return 401, {"err": "Feil passord"}
    act = d.get("action")
    name = clean(d.get("name", ""))
    with LOCK:
        if act == "overview":
            return 200, dict(ok=True, **overview_locked())
        if act == "clearfeed":
            BOARD["feed"] = []
            save()
            return 200, {"ok": True}
        if act == "grant":
            pid = BOARD["own"].get(name)
            if not pid:
                return 404, {"err": "Fant ikke spilleren"}
            try:
                amt = int(float(d.get("amount", 0)))
            except (TypeError, ValueError):
                amt = 0
            if not 1 <= amt <= 10000000:
                return 400, {"err": "Beløp må være mellom 1 og 10 000 000"}
            q = BOARD["grant"].setdefault(pid, [])
            gid = max(int(time.time() * 1000), (q[-1]["id"] + 1) if q else 0)
            q.append({"id": gid, "amt": amt})
            save()
            return 200, {"ok": True}
        if act == "wipe":
            for k in ("peak", "win", "mult"):
                BOARD[k] = {}
            BOARD["feed"] = []
            BOARD["own"] = {}
            BOARD["title"] = {}
            BOARD["seen"] = {}
            BOARD["grant"] = {}
            BOARD["epoch"] = int(time.time() * 1000)
            PK.update(status="lobby", players=[], host=None, h=None, msg="", winner=None, final=None, votes=[], timeup=False)
            save()
            return 200, {"ok": True, "epoch": BOARD["epoch"]}
        if act == "unban":
            for p in [p for p, n in BOARD["ban"].items() if n == name]:
                del BOARD["ban"][p]
            save()
            return 200, {"ok": True}
        if name not in BOARD["own"]:
            return 404, {"err": "Ukjent spiller"}
        pid = BOARD["own"][name]
        if act == "title":
            title = clean(d.get("title", ""))
            if title:
                BOARD["title"][name] = title
            else:
                BOARD["title"].pop(name, None)
        elif act == "ban":
            BOARD["ban"][pid] = name
            if PK["status"] == "lobby":
                PK["players"] = [p for p in PK["players"] if p["id"] != pid]
        elif act == "reset":
            for k in ("peak", "win", "mult"):
                BOARD[k][name] = 0
        elif act == "delete":
            for k in ("peak", "win", "mult"):
                BOARD[k].pop(name, None)
            BOARD["title"].pop(name, None)
            BOARD["own"].pop(name, None)
        else:
            return 400, {"err": "Ukjent handling"}
        save()
        return 200, {"ok": True}


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p in ("/", "/index.html"):
            self._send(200, HTML.encode("utf-8"), "text/html; charset=utf-8")
        elif p == "/api/board":
            qs = parse_qs(u.query)
            bid = (qs.get("id") or [""])[0][:64]
            try:
                ack = int(float((qs.get("ack") or ["0"])[0]))
            except ValueError:
                ack = 0
            mark_seen(bid)
            with LOCK:
                q = BOARD["grant"].get(bid, [])
                q[:] = [g for g in q if g["id"] > ack]
                if not q:
                    BOARD["grant"].pop(bid, None)
                pending = [dict(g) for g in q]
            body = snapshot()
            body["grants"] = pending
            self._send(200, json.dumps(body).encode("utf-8"), "application/json")
        elif p == "/api/poker":
            pid = (parse_qs(u.query).get("id") or [""])[0][:64]
            mark_seen(pid)
            with LOCK:
                pk_tick()
                st = pk_state(pid)
            self._send(200, json.dumps(st).encode("utf-8"), "application/json")
        else:
            self._send(404, b"Ikke funnet", "text/plain; charset=utf-8")

    def do_POST(self):
        code, out = 400, {"ok": False}
        try:
            n = int(self.headers.get("Content-Length", 0))
            if 0 < n <= 4096:
                d = json.loads(self.rfile.read(n))
                if isinstance(d, dict) and self.path == "/api/score":
                    code = update(d)
                    out = {"ok": code == 200}
                elif isinstance(d, dict) and self.path == "/api/admin":
                    code, out = admin_call(d)
                elif isinstance(d, dict) and self.path == "/api/poker":
                    pid = str(d.get("id", ""))[:64]
                    if len(pid) >= 8 and pid not in BOARD["ban"]:
                        with LOCK:
                            err = pk_do(pid, clean(d.get("name", "")), str(d.get("a", "")), d.get("amt"))
                            pk_tick()
                            out = pk_state(pid)
                            out["err"] = err
                        code = 200
        except Exception:
            code, out = 400, {"ok": False}
        self._send(code, json.dumps(out).encode("utf-8"), "application/json")

    def log_message(self, *args):
        pass

def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lan", action="store_true", help="la andre på nettverket bli med")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    lan = args.lan
    cloud = "PORT" in os.environ  # hosting-tjenester (Render m.fl.) setter PORT
    if cloud:
        args.port = int(os.environ["PORT"])
        lan = True
    if not lan and sys.stdin and sys.stdin.isatty():
        try:
            svar = input("Skal andre på samme nettverk kunne spille med deg? (j/N): ")
            lan = svar.strip().lower() in ("j", "ja", "y", "yes")
        except EOFError:
            pass
    load()
    host = "0.0.0.0" if lan else "127.0.0.1"
    server = None
    for port in range(args.port, args.port + (1 if cloud else 20)):  # fast port, slik at saldoen din huskes
        try:
            server = http.server.ThreadingHTTPServer((host, port), Handler)
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit("Fant ingen ledig port.")
    port = server.server_address[1]
    print(f"FakeStake kjører på http://127.0.0.1:{port}  (Ctrl+C for å avslutte)")
    if lan and not cloud:
        print(f"Del denne lenken med andre på samme nettverk: http://{lan_ip()}:{port}")
        print("Tillat tilgang hvis brannmuren spør.")
    if not cloud:
        webbrowser.open(f"http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAvsluttet.")


if __name__ == "__main__":
    main()
