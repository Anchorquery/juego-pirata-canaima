"""Lector de typetree en Python puro, tolerante y con traza, para depurar PlayMakerFSM."""
import struct

PRIM = {
    "SInt8": ("b", 1), "UInt8": ("B", 1), "char": ("c", 1), "bool": ("?", 1),
    "SInt16": ("h", 2), "UInt16": ("H", 2), "short": ("h", 2), "unsigned short": ("H", 2),
    "SInt32": ("i", 4), "UInt32": ("I", 4), "int": ("i", 4), "unsigned int": ("I", 4),
    "SInt64": ("q", 8), "UInt64": ("Q", 8), "long long": ("q", 8), "unsigned long long": ("Q", 8),
    "FileSize": ("q", 8), "float": ("f", 4), "double": ("d", 8), "Type*": ("i", 4),
}


class Node:
    __slots__ = ("type", "name", "level", "flag", "children")

    def __init__(self, t, n, lv, fl):
        self.type, self.name, self.level, self.flag, self.children = t, n, lv, fl, []


def build(nodes):
    root = None
    stack = []
    for n in nodes:
        node = Node(n.m_Type, n.m_Name, n.m_Level, n.m_MetaFlag)
        while stack and stack[-1].level >= node.level:
            stack.pop()
        if stack:
            stack[-1].children.append(node)
        else:
            root = node
        stack.append(node)
    return root


class Reader:
    def __init__(self, data, trace=False):
        self.d = data
        self.p = 0
        self.trace = trace
        self.log = []

    def align(self):
        self.p = (self.p + 3) & ~3

    def prim(self, t):
        fmt, size = PRIM[t]
        if self.p + size > len(self.d):
            raise EOFError(f"EOF reading {t} at {self.p}")
        v = struct.unpack_from("<" + fmt, self.d, self.p)[0]
        self.p += size
        return v

    def read(self, node, path=""):
        path = f"{path}.{node.name}"
        start = self.p
        if node.type in PRIM and not node.children:
            v = self.prim(node.type)
            if node.type == "char":
                v = v.decode("latin1")
        elif node.type == "string" and (not node.children or node.children[0].children[1].type == "char"):
            size = self.prim("int")
            if size < 0 or self.p + size > len(self.d):
                raise EOFError(f"bad string size {size} at {start} path {path}")
            v = self.d[self.p:self.p + size].decode("utf-8", "replace")
            self.p += size
            self.align()
        elif node.children and node.children[0].type == "Array" and node.type != "Array":
            # vector / list wrapper
            arr = node.children[0]
            v = self.read_array(arr, path)
            if (arr.flag & 0x4000):
                self.align()
        elif node.type == "Array":
            v = self.read_array(node, path)
        elif node.type == "TypelessData":
            size = self.prim("int")
            v = self.d[self.p:self.p + size]
            self.p += size
        else:
            v = {}
            for ch in node.children:
                v[ch.name] = self.read(ch, path)
        if node.flag & 0x4000:
            self.align()
        if self.trace:
            self.log.append((start, self.p, path, node.type))
        return v

    def read_array(self, arr, path):
        size = self.prim("int")
        if size < 0 or size > 10_000_000:
            raise EOFError(f"bad array size {size} at {self.p - 4} path {path}")
        elem = arr.children[1]
        if elem.type in PRIM and not elem.children:
            fmt, sz = PRIM[elem.type]
            if elem.type == "char":
                v = self.d[self.p:self.p + size].decode("latin1")
                self.p += size
                return v
            if self.p + sz * size > len(self.d):
                raise EOFError(f"EOF array {path}")
            v = list(struct.unpack_from("<" + fmt * size, self.d, self.p))
            self.p += sz * size
            return v
        return [self.read(elem, path + "[]") for _ in range(size)]
