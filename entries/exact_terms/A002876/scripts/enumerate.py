#!/usr/bin/env python3
"""Exact weighted linear spaces by complete point extension and nauty.

Dependency: pynauty. Lines of size 2 are implicit; store all longer lines as
point bit masks. No geometric realizability constraint is imposed.
"""
import argparse
import itertools
import json
import math
import time
from pathlib import Path
import pynauty

def bits(mask):
    while mask:
        bit=mask&-mask;yield bit.bit_length()-1;mask-=bit

def incidence_graph(n,lines,weights=None):
    if weights is None:weights=(1,)*n
    adjacency={i:[] for i in range(n+len(lines))}
    for j,line in enumerate(lines,n):
        for i in bits(line):adjacency[i].append(j);adjacency[j].append(i)
    coloring=[{i for i,w in enumerate(weights) if w==a} for a in sorted(set(weights))]
    if lines:coloring.append(set(range(n,n+len(lines))))
    return pynauty.Graph(n+len(lines),adjacency_dict=adjacency,vertex_coloring=coloring)

def certificate(n,lines,weights=None):
    return pynauty.certificate(incidence_graph(n,lines,weights))

def generator_orbits(n,lines,total):
    # A second route: obtain the unweighted automorphism generators once,
    # then count connected components of their action on all compositions.
    generators=pynauty.autgrp(incidence_graph(n,lines))[0]
    assignments=list(compositions(total,n));index={w:i for i,w in enumerate(assignments)}
    parent=list(range(len(assignments)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,weights in enumerate(assignments):
        for g in generators:
            transformed=[0]*n
            for v,w in enumerate(weights):transformed[g[v]]=w
            j=index[tuple(transformed)]
            parent[find(i)]=find(j)
    return sum(find(i)==i for i in range(len(assignments)))

def all_lines(n,longs):
    covered=set()
    for line in longs:
        covered.update(itertools.combinations(bits(line),2))
    return tuple(longs)+tuple((1<<i)|(1<<j) for i,j in itertools.combinations(range(n),2)
                             if (i,j) not in covered)

def extend(n,longs):
    lines=all_lines(n,longs);new=1<<n
    def choose(start,used,chosen):
        selected=set(chosen)
        yield tuple(sorted([x for x in longs if x not in selected]+[x|new for x in chosen]))
        for i in range(start,len(lines)):
            if not used&lines[i]:yield from choose(i+1,used|lines[i],chosen+(lines[i],))
    return choose(0,0,())

def valid(n,lines):
    return all(x.bit_count()>=3 and x>>n==0 for x in lines) and all(
        (a&b).bit_count()<=1 for a,b in itertools.combinations(lines,2))

def connected(n,lines):
    if n==1:return True
    seen=1
    while True:
        old=seen
        for line in lines:
            if line&seen:seen|=line
        if seen==old:return seen==(1<<n)-1

def compositions(total,parts):
    if parts==1:
        if total>=1:yield (total,)
        return
    for first in range(1,total-parts+2):
        for tail in compositions(total-first,parts-1):yield (first,)+tail

def euler(connected_counts,N):
    a=[1]+[0]*N
    for size,count in enumerate(connected_counts,1):
        old=a[:]
        for n in range(size,N+1):
            a[n]+=sum(old[n-k*size]*math.comb(count+k-1,k)
                      for k in range(1,n//size+1)) if count else 0
    return a[1:]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--max-n',type=int,default=10)
    ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    if not 8<=args.max_n<=10:ap.error('This enumerator supports 8 <= max-n <= 10')
    start=time.monotonic();N=args.max_n;spaces={1:[()]};generation=[]
    for n in range(2,N+1):
        unique={};candidates=0
        for parent in spaces[n-1]:
            for child in extend(n-1,parent):
                candidates+=1
                key=certificate(n,child)
                if key not in unique:
                    assert valid(n,child);unique[key]=child
        spaces[n]=list(unique.values())
        row={'points':n,'count':len(unique),'candidates':candidates,
             'connected':sum(connected(n,x) for x in unique.values())}
        generation.append(row);print(json.dumps(row),flush=True)
    assert [len(spaces[n]) for n in range(1,N+1)]==[1,1,2,3,5,10,24,69,384,5250][:N]
    assert [sum(connected(n,x) for x in spaces[n]) for n in range(1,N+1)]==[1,0,1,1,2,4,13,42,308,4845][:N]
    totals=[];conn=[];decompositions=[]
    for weight in range(1,N+1):
        count=0;c_count=0;pieces=[]
        for n in range(1,weight+1):
            nw=0;nc=0
            for lines in spaces[n]:
                if n==weight:num=1
                else:
                    orbits={(tuple(sorted(ws)),certificate(n,lines,ws))
                            for ws in compositions(weight,n)}
                    num=len(orbits)
                    assert num==generator_orbits(n,lines,weight)
                nw+=num
                if connected(n,lines):nc+=num
            count+=nw;c_count+=nc
            pieces.append({'points':n,'total':nw,'connected':nc})
        totals.append(count);conn.append(c_count);decompositions.append(pieces)
        print(json.dumps({'weight':weight,'A002876':count,'A002877':c_count}),flush=True)
    assert totals[:8]==[1,2,4,8,16,36,85,239]
    assert conn[:8]==[1,1,2,3,6,13,35,116]
    assert euler(conn,N)==totals
    result={'A002876':totals,'A002877':conn,'generation':generation,
            'by_weight_and_points':decompositions,'seconds':time.monotonic()-start,
            'nauty_version':pynauty.__version__,'euler_transform_matches':True,
            'canonical_label_vs_generator_orbits_match':True}
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    (args.output/'unweighted_spaces.json').write_text(json.dumps(spaces)+'\n')
    for sid,values in [('002876',totals),('002877',conn)]:
        (args.output/f'b{sid}.txt').write_text(''.join(f'{n} {a}\n' for n,a in enumerate(values,1)))
    print('Verified; seconds:',time.monotonic()-start,flush=True)

if __name__=='__main__':main()
