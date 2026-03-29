#!/usr/bin/env python3
"""Knowledge graph: triples, SPARQL-like queries, inference, path finding."""
import sys
from collections import defaultdict

class Triple:
    def __init__(self, subject, predicate, obj):
        self.s, self.p, self.o = subject, predicate, obj
    def __repr__(self): return f"({self.s} --{self.p}--> {self.o})"

class KnowledgeGraph:
    def __init__(self):
        self.triples = []; self.spo = defaultdict(set)
        self.pos = defaultdict(set); self.osp = defaultdict(set)
    def add(self, s, p, o):
        t = Triple(s, p, o); self.triples.append(t)
        self.spo[(s,p)].add(o); self.pos[(p,o)].add(s); self.osp[(o,s)].add(p)
    def query(self, s=None, p=None, o=None):
        results = []
        for t in self.triples:
            if (s is None or t.s == s) and (p is None or t.p == p) and (o is None or t.o == o):
                results.append(t)
        return results
    def objects(self, s, p): return self.spo.get((s,p), set())
    def subjects(self, p, o): return self.pos.get((p,o), set())
    def infer_transitive(self, predicate):
        changed = True
        while changed:
            changed = False; new = []
            for t1 in self.triples:
                if t1.p != predicate: continue
                for t2 in self.triples:
                    if t2.p == predicate and t2.s == t1.o:
                        if t2.o not in self.spo.get((t1.s, predicate), set()):
                            new.append((t1.s, predicate, t2.o)); changed = True
            for s,p,o in new: self.add(s,p,o)
    def shortest_path(self, start, end, max_depth=5):
        from collections import deque
        queue = deque([(start, [(start, None)])]); visited = {start}
        while queue:
            node, path = queue.popleft()
            if node == end: return path
            if len(path) > max_depth: continue
            for t in self.triples:
                if t.s == node and t.o not in visited:
                    visited.add(t.o); queue.append((t.o, path + [(t.o, t.p)]))
                if t.o == node and t.s not in visited:
                    visited.add(t.s); queue.append((t.s, path + [(t.s, f"inv_{t.p}")]))
        return None

def main():
    kg = KnowledgeGraph()
    kg.add("Python","is_a","Language"); kg.add("Language","is_a","Tool")
    kg.add("Python","created_by","Guido"); kg.add("Guido","works_at","Microsoft")
    kg.add("Rust","is_a","Language"); kg.add("Rust","created_by","Graydon")
    kg.add("JavaScript","is_a","Language"); kg.add("JavaScript","runs_on","Browser")
    print("Languages:", [t.s for t in kg.query(p="is_a", o="Language")])
    print("Python objects:", kg.objects("Python", "is_a"))
    kg.infer_transitive("is_a")
    print("After inference - Python is_a:", kg.objects("Python", "is_a"))
    path = kg.shortest_path("Python", "Microsoft")
    if path: print("Path Python->Microsoft:", " -> ".join(f"{n}({p})" if p else n for n,p in path))

if __name__ == "__main__": main()
