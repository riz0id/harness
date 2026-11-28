GRAMMAR: str = r"""
start: block

block: line* tail

line: SPACE? (statement SPACE?)? COMMENT? SEP

tail: (SPACE? statement)? SPACE? COMMENT?

statement: pipeline (SPACE? ANDOR SPACE? pipeline)*

pipeline: command (SPACE? PIPE SPACE? command)*

command: simple_command
    | variable_assignment
    | grouping
    | brace_group
    | function_definition

simple_command: command_word (SPACE argument)*

argument: word
    | redirection

redirection: REDIR SPACE? word

command_word: (CMD_BARE | single_quoted | double_quoted | variable_expansion) piece*

word: piece+

piece: BARE | single_quoted | double_quoted | variable_expansion

variable_assignment: ASSIGN_NAME word?

grouping: "(" block ")"

brace_group: LBRACE block RBRACE

function_definition: function_name SPACE? "(" SPACE? ")" SPACE? brace_group

function_name: CMD_BARE

single_quoted: "'" SQ_TEXT? "'"

double_quoted: "\"" dq_piece* "\""

dq_piece: DQ_TEXT | variable_expansion

variable_expansion: "$" variable_name

variable_name: NAME

NAME: /[^ \t\n;&|<>()$'"\/:]+/
ASSIGN_NAME: /[A-Za-z_][A-Za-z0-9_]*=/
SPACE: /[ \t]+/
SEP: /[;\n]/
COMMENT: /#[^\n]*/
PIPE: /\|(?!\|)/
ANDOR: /&&|\|\|/
REDIR: /&>>|&>!|&>|&</
LBRACE: /\{(?![^ \t\n;&|<>()$'"])/
RBRACE: /\}(?![^ \t\n;&|<>()$'"])/
BARE: /[^ \t\n;&|<>()$'"#][^ \t\n;&|<>()$'"]*/
CMD_BARE: /(?![A-Za-z_][A-Za-z0-9_]*=)(?!(?:\{|\})(?![^ \t\n;&|<>()$'"]))[^ \t\n;&|<>()$'"#][^ \t\n;&|<>()$'"]*/
SQ_TEXT: /[^']+/
DQ_TEXT: /[^"$]+/
"""
