GRAMMAR: str = r"""
start: block

block: line* tail

line: SPACE? (statement SPACE?)? COMMENT? (SEP | DSEMI)

tail: (SPACE? statement)? SPACE? COMMENT?

statement: pipeline (SPACE? ANDOR SPACE? pipeline)* (SPACE? BG)?

pipeline: command (SPACE? PIPE SPACE? command)*

command: simple_command
    | assignment_list
    | grouping
    | test_form
    | function_head

simple_command: assignment_list SPACE command_word (SPACE argument)*
    | command_word plain_redirect? (SPACE argument)* (SPACE? CASE_RPAR (SPACE argument)*)?

assignment_list: variable_assignment (SPACE variable_assignment)*

argument: word
    | redirection
    | word plain_redirect

redirection: IO_NUMBER? REDIR SPACE? word
    | IO_NUMBER? DUP FD

plain_redirect: REDIR SPACE? word

command_word: (CMD_BARE | single_quoted | double_quoted | variable_expansion | command_substitution | param_expansion | arith_expansion) piece*

word: piece+

piece: BARE | ESCAPED | single_quoted | double_quoted | variable_expansion | command_substitution | param_expansion | arith_expansion

variable_assignment: ASSIGN_NAME word?

grouping: "(" block ")"

test_form: TEST_OPEN (SPACE test_item)* SPACE TEST_CLOSE

test_item: word | ANDOR | PIPE | TEST_LPAR | TEST_RPAR

function_head: function_name SPACE? "(" SPACE? ")" (SPACE argument)*

function_name: CMD_BARE

single_quoted: "'" SQ_TEXT? "'"

double_quoted: "\"" dq_piece* "\""

dq_piece: DQ_TEXT | variable_expansion | command_substitution | param_expansion | arith_expansion

variable_expansion: "$" variable_name

variable_name: NAME

command_substitution: CMDSUB_OPEN block ")"

arith_expansion: "$((" ARITH_BODY "))"

param_expansion: "${" variable_name (PARAM_OP param_word)? "}"

param_word: (PARAM_TEXT | single_quoted | double_quoted | variable_expansion | command_substitution)*

NAME: /[^ \t\n;&|<>()$'"\/:\\{}]+/
ASSIGN_NAME: /[A-Za-z_][A-Za-z0-9_]*=/
SPACE: /(?:[ \t]|\\\n)+/
SEP: /;(?!;)|\n/
DSEMI: /;;/
COMMENT: /#[^\n]*/
PIPE: /\|(?!\|)/
ANDOR: /&&|\|\|/
BG: /&(?![&>])/
REDIR: /&>>|&>!|&>|&<|<<-|<<|>>|>\||>|</
DUP: /[<>]&/
FD: /[0-9]+/
IO_NUMBER: /[0-9]+(?=[<>])/
ESCAPED: /\\[^\n]/
BARE: /(?![0-9]+[<>])[^ \t\n;&|<>()$'"#\\][^ \t\n;&|<>()$'"\\]*/
CMD_BARE: /(?![A-Za-z_][A-Za-z0-9_]*=)(?!\[\[(?![^ \t\n;&|<>()$'"]))(?![0-9]+[<>])[^ \t\n;&|<>()$'"#\\][^ \t\n;&|<>()$'"\\]*/
SQ_TEXT: /[^']+/
DQ_TEXT: /[^"$]+/
ARITH_BODY: /(?:[^()\n]|\([^()\n]*\))+/
CMDSUB_OPEN: /\$\((?!\()/
PARAM_OP: /:?[-=+?]/
PARAM_TEXT: /[^ \t\n;&|<>()$'"#\\}][^ \t\n;&|<>()$'"\\}]*/
TEST_OPEN: /\[\[(?![^ \t\n;&|<>()$'"])/
TEST_CLOSE: /\]\](?![^ \t\n;&|<>()$'"])/
TEST_LPAR: /\(/
TEST_RPAR: /\)/
CASE_RPAR: /\)/
"""
