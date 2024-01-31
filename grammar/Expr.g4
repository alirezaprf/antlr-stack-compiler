grammar Expr;

program: function_list EOF;

function_list: function_def function_list | function_def;

function_def:
	type IDENTIFIER '(' arguments? ')' block
	| type IDENTIFIER '(' ')' block;

arguments: argument (',' argument)*;

argument: type IDENTIFIER;

type: 'int' | 'double' | 'boolean' | 'void';

block: '{' statement_list '}';

statement_list: statement statement_list | empty;

statement: conditionWithElse | conditionNoElse;

conditionWithElse:
	'if' '(' expression ')' conditionWithElse 'else' conditionWithElse
	| ';'
	| block
	| type var_list ';'
	| IDENTIFIER '=' expression ';'
	| IDENTIFIER '++' ';'
	| IDENTIFIER '--' ';'
	| 'return' ';'
	| 'return' expression ';'
	| loop_stmt
	| expression ';';

conditionNoElse:
	'if' '(' expression ')' statement
	| 'if' '(' expression ')' conditionWithElse 'else' conditionNoElse;

loop_stmt:
	'loop' expression statement
	| 'do-loop' statement 'until' expression
	| 'for-loop' '(' init_stmt ';' expression ';' post_stmt ')' statement;

init_stmt: type IDENTIFIER '=' expression;

post_stmt:
	IDENTIFIER '=' expression
	| IDENTIFIER '++'
	| IDENTIFIER '--'
	| empty;

var_list: var_list var | var;

var: IDENTIFIER | IDENTIFIER '=' expression;

expression: orExp;

orExp:
	andExp
	| orExp '||' andExp
	| orExp 'xor' andExp;

andExp:
	equalityExp
	| andExp '&&' equalityExp;

equalityExp:
	relationalExp (('==' | '!=') relationalExp)?;

relationalExp:
	addSubExp (
		('<' | '>' | '<=' | '>=') addSubExp
	)?;

addSubExp:
	multiplicativeExp
	| addSubExp ('+' | '-') multiplicativeExp;

multiplicativeExp:
	unaryExp
	| multiplicativeExp ('*' | '/') unaryExp;

unaryExp:
	primaryExp
	| <assoc = right> '-' unaryExp
	| <assoc = right> '!' unaryExp;

primaryExp:
	number
	| 'true'
	| 'false'
	| IDENTIFIER
	| IDENTIFIER '(' ')'
	| IDENTIFIER '(' parameters ')'
	| '(' expression ')';

goto_expression: 'goto' LABEL ':' ;

struct_expression : 'struct' IDENTIFIER '{' (type var_list ';')+ '}' ;

number: INTEGER | DOUBLE;

parameters: expression (',' expression)*;

empty:;

IDENTIFIER: [a-zA-Z_][a-zA-Z_0-9]*;

LABEL: [a-zA-Z_][a-zA-Z_0-9]*;

INTEGER: [0-9]+;

DOUBLE: [0-9]+ '.' [0-9]+;


WS: [ \t\r\n]+ -> skip;
COMMENT_BLOCK : '/*' ~('*'|'/')+ '*/' -> skip;
LINE_COMMENT : '//' ~[\r\n]* -> skip;