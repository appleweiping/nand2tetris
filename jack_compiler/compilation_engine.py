"""Jack compilation engine — Nand2Tetris Projects 10 & 11.

Recursive-descent parser for the Jack grammar. Runs in two modes:
  * mode="xml": emit the Project-10 parse-tree XML (matches the reference .xml).
  * mode="vm":  emit Project-11 VM code via a SymbolTable + VMWriter.

Both modes share the same grammar walk; each grammar rule optionally writes XML
and/or VM as it recognises the construct.
"""
from __future__ import annotations

from tokenizer import JackTokenizer, Token, TokenType
from symbol_table import SymbolTable
from vm_writer import VMWriter, ARITH, UNARY


OPS = set("+-*/&|<>=")
KEYWORD_CONSTANTS = {"true", "false", "null", "this"}


class CompilationEngine:
    def __init__(self, source: str, mode: str = "vm"):
        self.tk = JackTokenizer(source)
        self.mode = mode
        self.xml: list[str] = []
        self._indent = 0
        self.st = SymbolTable()
        self.vm = VMWriter()
        self.class_name = ""
        self._label_id = 0
        self.tk.advance()  # load the first token

    # -- token helpers ------------------------------------------------------
    @property
    def _cur(self) -> Token:
        return self.tk.current

    def _next(self):
        if self.tk.has_more_tokens():
            self.tk.advance()

    def _emit_terminal(self):
        """Write the current token as an XML terminal, then advance."""
        t = self._cur
        if self.mode == "xml":
            self._w(f"<{t.type.value}> {t.xml_value()} </{t.type.value}>")
        self._next()

    def _eat(self, value: str):
        if self._cur.value != value:
            raise SyntaxError(f"expected {value!r}, got {self._cur.value!r}")
        self._emit_terminal()

    # -- XML helpers --------------------------------------------------------
    def _w(self, line: str):
        self.xml.append("  " * self._indent + line)

    def _open(self, tag: str):
        if self.mode == "xml":
            self._w(f"<{tag}>")
        self._indent += 1

    def _close(self, tag: str):
        self._indent -= 1
        if self.mode == "xml":
            self._w(f"</{tag}>")

    def _uid(self) -> int:
        self._label_id += 1
        return self._label_id

    # -- grammar: class -----------------------------------------------------
    def compile_class(self):
        self._open("class")
        self._eat("class")
        self.class_name = self._cur.value
        self._emit_terminal()             # class name
        self._eat("{")
        while self._cur.value in ("static", "field"):
            self.compile_class_var_dec()
        while self._cur.value in ("constructor", "function", "method"):
            self.compile_subroutine()
        self._eat("}")
        self._close("class")

    def compile_class_var_dec(self):
        self._open("classVarDec")
        kind = "static" if self._cur.value == "static" else "field"
        self._emit_terminal()             # static | field
        var_type = self._cur.value
        self._emit_terminal()             # type
        self._define_and_emit(var_type, kind)
        while self._cur.value == ",":
            self._eat(",")
            self._define_and_emit(var_type, kind)
        self._eat(";")
        self._close("classVarDec")

    def _define_and_emit(self, var_type: str, kind: str):
        name = self._cur.value
        if self.mode == "vm":
            self.st.define(name, var_type, kind)
        self._emit_terminal()             # varName

    # -- grammar: subroutine ------------------------------------------------
    def compile_subroutine(self):
        self._open("subroutineDec")
        self.st.start_subroutine()
        sub_kind = self._cur.value        # constructor | function | method
        self._emit_terminal()
        self._emit_terminal()             # return type (void | type)
        sub_name = self._cur.value
        self._emit_terminal()             # subroutine name

        if self.mode == "vm" and sub_kind == "method":
            # 'this' is argument 0 for methods.
            self.st.define("this", self.class_name, "arg")

        self._eat("(")
        self.compile_parameter_list()
        self._eat(")")
        self._compile_subroutine_body(sub_kind, sub_name)
        self._close("subroutineDec")

    def compile_parameter_list(self):
        self._open("parameterList")
        if self._cur.value != ")":
            self._compile_param()
            while self._cur.value == ",":
                self._eat(",")
                self._compile_param()
        self._close("parameterList")

    def _compile_param(self):
        ptype = self._cur.value
        self._emit_terminal()             # type
        name = self._cur.value
        if self.mode == "vm":
            self.st.define(name, ptype, "arg")
        self._emit_terminal()             # name

    def _compile_subroutine_body(self, sub_kind: str, sub_name: str):
        self._open("subroutineBody")
        self._eat("{")
        while self._cur.value == "var":
            self.compile_var_dec()

        if self.mode == "vm":
            n_locals = self.st.var_count("var")
            self.vm.write_function(f"{self.class_name}.{sub_name}", n_locals)
            if sub_kind == "constructor":
                # allocate object: Memory.alloc(#fields); anchor THIS.
                n_fields = self.st.var_count("field")
                self.vm.write_push("constant", n_fields)
                self.vm.write_call("Memory.alloc", 1)
                self.vm.write_pop("pointer", 0)
            elif sub_kind == "method":
                # THIS = argument 0
                self.vm.write_push("argument", 0)
                self.vm.write_pop("pointer", 0)

        self.compile_statements()
        self._eat("}")
        self._close("subroutineBody")

    def compile_var_dec(self):
        self._open("varDec")
        self._eat("var")
        var_type = self._cur.value
        self._emit_terminal()             # type
        self._define_and_emit(var_type, "var")
        while self._cur.value == ",":
            self._eat(",")
            self._define_and_emit(var_type, "var")
        self._eat(";")
        self._close("varDec")

    # -- grammar: statements ------------------------------------------------
    def compile_statements(self):
        self._open("statements")
        while self._cur.value in ("let", "if", "while", "do", "return"):
            {
                "let": self.compile_let,
                "if": self.compile_if,
                "while": self.compile_while,
                "do": self.compile_do,
                "return": self.compile_return,
            }[self._cur.value]()
        self._close("statements")

    def compile_let(self):
        self._open("letStatement")
        self._eat("let")
        name = self._cur.value
        self._emit_terminal()             # varName
        is_array = self._cur.value == "["
        if is_array:
            # push base; compile index; base+index on stack top.
            if self.mode == "vm":
                self.vm.write_push(self.st.segment_of(name), self.st.index_of(name))
            self._eat("[")
            self.compile_expression()
            self._eat("]")
            if self.mode == "vm":
                self.vm.write_arithmetic("add")
        self._eat("=")
        self.compile_expression()
        self._eat(";")
        if self.mode == "vm":
            if is_array:
                self.vm.write_pop("temp", 0)     # stash rhs
                self.vm.write_pop("pointer", 1)   # THAT = base+index
                self.vm.write_push("temp", 0)
                self.vm.write_pop("that", 0)
            else:
                self.vm.write_pop(self.st.segment_of(name), self.st.index_of(name))
        self._close("letStatement")

    def compile_if(self):
        self._open("ifStatement")
        self._eat("if")
        self._eat("(")
        self.compile_expression()
        self._eat(")")
        n = self._uid()
        else_lbl, end_lbl = f"IF_FALSE{n}", f"IF_END{n}"
        if self.mode == "vm":
            self.vm.write_arithmetic("not")
            self.vm.write_if(else_lbl)
        self._eat("{")
        self.compile_statements()
        self._eat("}")
        has_else = self._cur.value == "else"
        if self.mode == "vm" and has_else:
            self.vm.write_goto(end_lbl)
        if self.mode == "vm":
            self.vm.write_label(else_lbl)
        if has_else:
            self._eat("else")
            self._eat("{")
            self.compile_statements()
            self._eat("}")
            if self.mode == "vm":
                self.vm.write_label(end_lbl)
        self._close("ifStatement")

    def compile_while(self):
        self._open("whileStatement")
        n = self._uid()
        top_lbl, end_lbl = f"WHILE_EXP{n}", f"WHILE_END{n}"
        if self.mode == "vm":
            self.vm.write_label(top_lbl)
        self._eat("while")
        self._eat("(")
        self.compile_expression()
        self._eat(")")
        if self.mode == "vm":
            self.vm.write_arithmetic("not")
            self.vm.write_if(end_lbl)
        self._eat("{")
        self.compile_statements()
        self._eat("}")
        if self.mode == "vm":
            self.vm.write_goto(top_lbl)
            self.vm.write_label(end_lbl)
        self._close("whileStatement")

    def compile_do(self):
        self._open("doStatement")
        self._eat("do")
        self._compile_subroutine_call()
        if self.mode == "vm":
            self.vm.write_pop("temp", 0)   # discard the returned void value
        self._eat(";")
        self._close("doStatement")

    def compile_return(self):
        self._open("returnStatement")
        self._eat("return")
        if self._cur.value != ";":
            self.compile_expression()
        elif self.mode == "vm":
            self.vm.write_push("constant", 0)   # void -> push 0
        if self.mode == "vm":
            self.vm.write_return()
        self._eat(";")
        self._close("returnStatement")

    # -- grammar: expressions ----------------------------------------------
    def compile_expression(self):
        self._open("expression")
        self.compile_term()
        while self._cur.value in OPS:
            op = self._cur.value
            self._emit_terminal()         # operator
            self.compile_term()
            if self.mode == "vm":
                if op == "*":
                    self.vm.write_call("Math.multiply", 2)
                elif op == "/":
                    self.vm.write_call("Math.divide", 2)
                else:
                    self.vm.write_arithmetic(ARITH[op])
        self._close("expression")

    def compile_term(self):
        self._open("term")
        t = self._cur

        if t.type == TokenType.INT_CONST:
            if self.mode == "vm":
                self.vm.write_push("constant", int(t.value))
            self._emit_terminal()
        elif t.type == TokenType.STRING_CONST:
            if self.mode == "vm":
                self._compile_string(t.value)
            self._emit_terminal()
        elif t.value in KEYWORD_CONSTANTS:
            if self.mode == "vm":
                self._compile_keyword_constant(t.value)
            self._emit_terminal()
        elif t.value == "(":
            self._eat("(")
            self.compile_expression()
            self._eat(")")
        elif t.value in ("-", "~"):
            op = t.value
            self._emit_terminal()         # unary op
            self.compile_term()
            if self.mode == "vm":
                self.vm.write_arithmetic(UNARY[op])
        elif t.type == TokenType.IDENTIFIER:
            nxt = self.tk.peek()
            if nxt and nxt.value == "[":
                name = t.value
                self._emit_terminal()     # varName
                if self.mode == "vm":
                    self.vm.write_push(self.st.segment_of(name), self.st.index_of(name))
                self._eat("[")
                self.compile_expression()
                self._eat("]")
                if self.mode == "vm":
                    self.vm.write_arithmetic("add")
                    self.vm.write_pop("pointer", 1)
                    self.vm.write_push("that", 0)
            elif nxt and nxt.value in (".", "("):
                self._compile_subroutine_call()
            else:
                name = t.value
                if self.mode == "vm":
                    self.vm.write_push(self.st.segment_of(name), self.st.index_of(name))
                self._emit_terminal()     # plain varName
        else:
            raise SyntaxError(f"unexpected term {t.value!r}")

        self._close("term")

    def _compile_subroutine_call(self):
        """foo(...)  |  Class.foo(...)  |  obj.foo(...)  — emits call in vm mode."""
        first = self._cur.value
        self._emit_terminal()             # identifier
        n_args = 0
        if self._cur.value == ".":
            self._eat(".")
            method = self._cur.value
            self._emit_terminal()         # subroutine name
            if self.mode == "vm":
                if self.st.has(first):
                    # obj.method(...) -> push obj as arg0, call Type.method
                    self.vm.write_push(self.st.segment_of(first), self.st.index_of(first))
                    callee = f"{self.st.type_of(first)}.{method}"
                    n_args = 1
                else:
                    callee = f"{first}.{method}"   # Class.function(...)
            self._eat("(")
            n_args += self.compile_expression_list()
            self._eat(")")
            if self.mode == "vm":
                self.vm.write_call(callee, n_args)
        else:
            # bare method call on the current object: this.method(...)
            if self.mode == "vm":
                self.vm.write_push("pointer", 0)
                n_args = 1
                callee = f"{self.class_name}.{first}"
            self._eat("(")
            n_args += self.compile_expression_list()
            self._eat(")")
            if self.mode == "vm":
                self.vm.write_call(callee, n_args)

    def compile_expression_list(self) -> int:
        self._open("expressionList")
        count = 0
        if self._cur.value != ")":
            self.compile_expression()
            count += 1
            while self._cur.value == ",":
                self._eat(",")
                self.compile_expression()
                count += 1
        self._close("expressionList")
        return count

    # -- vm-mode literal helpers -------------------------------------------
    def _compile_keyword_constant(self, kw: str):
        if kw == "true":
            self.vm.write_push("constant", 0)
            self.vm.write_arithmetic("not")   # 0xFFFF = true
        elif kw in ("false", "null"):
            self.vm.write_push("constant", 0)
        elif kw == "this":
            self.vm.write_push("pointer", 0)

    def _compile_string(self, s: str):
        self.vm.write_push("constant", len(s))
        self.vm.write_call("String.new", 1)
        for ch in s:
            self.vm.write_push("constant", ord(ch))
            self.vm.write_call("String.appendChar", 2)

    # -- outputs ------------------------------------------------------------
    def xml_output(self) -> str:
        return "\n".join(self.xml) + "\n"

    def vm_output(self) -> str:
        return self.vm.code()


def compile_to_xml(source: str) -> str:
    eng = CompilationEngine(source, mode="xml")
    eng.compile_class()
    return eng.xml_output()


def compile_to_vm(source: str) -> str:
    eng = CompilationEngine(source, mode="vm")
    eng.compile_class()
    return eng.vm_output()
