# Generated from Expr.g4 by ANTLR 4.13.0
from antlr4 import *
from ExprParser import ExprParser
from symbol_table import SymbolTable

class Labeler:
    def __init__(self) -> None:
        self.__current_index = -1
    def current(self):
        if self.__current_index <0 :
            raise Exception("no label")
        
        label =  f"label_{self.__current_index}" 
        return label
    
    def new_label(self):
        self.__current_index += 1
        return self.current()

# This class defines a complete listener for a parse tree produced by ExprParser.
class ExprListener(ParseTreeListener):

    def __init__(self):
        self.symbol_table = SymbolTable("root")
        self.labeler = Labeler()
        self.code = ""

    # Enter a parse tree produced by ExprParser#program.
    def enterProgram(self, ctx: ExprParser.ProgramContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#program.

    def exitProgram(self, ctx: ExprParser.ProgramContext):
        # ctx.code += "\nreturn 0;"
        print(ctx.function_list().code)

    # Enter a parse tree produced by ExprParser#function_list.

    def enterFunction_list(self, ctx: ExprParser.Function_listContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#function_list.

    def exitFunction_list(self, ctx: ExprParser.Function_listContext):
        if ctx.function_def():
            ctx.code = ctx.function_def().code 
            
        if ctx.function_list():
            ctx.code = ctx.function_def().code + ctx.function_list().code

    # Enter a parse tree produced by ExprParser#function_def.

    def enterFunction_def(self, ctx: ExprParser.Function_defContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#function_def.

    def exitFunction_def(self, ctx: ExprParser.Function_defContext):
        if ctx.arguments():
            new_label = ctx.IDENTIFIER().getText()
            ctx.code = f"""
            {new_label}:
            {ctx.arguments().code}
            {ctx.block().code}
            bottom++;
            goto m[bottom-1];
            """
        else:
            new_label = ctx.IDENTIFIER().getText()
            ctx.code = f"""
            {new_label}:
            {ctx.block().code}
            bottom++;
            goto m[bottom-1];
            """
            
            

    # Enter a parse tree produced by ExprParser#arguments.

    def enterArguments(self, ctx: ExprParser.ArgumentsContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#arguments.

    def exitArguments(self, ctx: ExprParser.ArgumentsContext):
        if len(ctx.children) == 1 :
            ctx.code = ctx.argument(0).code
        else:
            ctx.code =""
            for c in ctx.children:
                ctx.code += c.code
            
    # Enter a parse tree produced by ExprParser#argument.

    def enterArgument(self, ctx: ExprParser.ArgumentContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#argument.

    def exitArgument(self, ctx: ExprParser.ArgumentContext):
        pass

    # Enter a parse tree produced by ExprParser#type.

    def enterType(self, ctx: ExprParser.TypeContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#type.

    def exitType(self, ctx: ExprParser.TypeContext):
        pass

    # Enter a parse tree produced by ExprParser#block.

    def enterBlock(self, ctx: ExprParser.BlockContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#block.

    def exitBlock(self, ctx: ExprParser.BlockContext):
        ctx.code = ctx.statement_list().code

    # Enter a parse tree produced by ExprParser#statement_list.

    def enterStatement_list(self, ctx: ExprParser.Statement_listContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#statement_list.

    def exitStatement_list(self, ctx: ExprParser.Statement_listContext):
        if ctx.statement_list():
            ctx.code = ctx.statement().code + ctx.statement_list().code
        elif ctx.statement():
            ctx.code = ctx.statement().code
        else:
            ctx.code = ""
            

    # Enter a parse tree produced by ExprParser#statement.

    def enterStatement(self, ctx: ExprParser.StatementContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#statement.

    def exitStatement(self, ctx: ExprParser.StatementContext):
        if ctx.conditionWithElse():
            ctx.code = ctx.conditionWithElse().code
        
        if ctx.conditionNoElse():
            ctx.code = ctx.conditionNoElse().code
        

    # Enter a parse tree produced by ExprParser#conditionWithElse.

    def enterConditionWithElse(self, ctx: ExprParser.ConditionWithElseContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#conditionWithElse.

    def exitConditionWithElse(self, ctx: ExprParser.ConditionWithElseContext):
        if ctx.getText() == ";":
            ctx.code = ""
        elif ctx.block():
            ctx.code = ctx.block().code
        elif ctx.var_list():
            ctx.code = ctx.var_list().code
        elif 'return' in ctx.getText():
            if ctx.expression():
                ctx.code = f"""
                {ctx.expression().code}
                bottom++ ; goto [bottom-1];
                """
            else:
                ctx.code = " bottom++ ; goto [bottom-1];"

        elif ctx.expression():
            ctx.code = ctx.expression().code
        elif ctx.loop_stmt():
            ctx.code = ctx.loop_stmt().code
            
    # Enter a parse tree produced by ExprParser#conditionNoElse.

    def enterConditionNoElse(self, ctx: ExprParser.ConditionNoElseContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#conditionNoElse.

    def exitConditionNoElse(self, ctx: ExprParser.ConditionNoElseContext):
        pass

    # Enter a parse tree produced by ExprParser#loop_stmt.

    def enterLoop_stmt(self, ctx: ExprParser.Loop_stmtContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#loop_stmt.

    def exitLoop_stmt(self, ctx: ExprParser.Loop_stmtContext):
        pass

    # Enter a parse tree produced by ExprParser#init_stmt.

    def enterInit_stmt(self, ctx: ExprParser.Init_stmtContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#init_stmt.

    def exitInit_stmt(self, ctx: ExprParser.Init_stmtContext):
        pass

    # Enter a parse tree produced by ExprParser#post_stmt.

    def enterPost_stmt(self, ctx: ExprParser.Post_stmtContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#post_stmt.

    def exitPost_stmt(self, ctx: ExprParser.Post_stmtContext):
        pass

    # Enter a parse tree produced by ExprParser#var_list.

    def enterVar_list(self, ctx: ExprParser.Var_listContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#var_list.

    def exitVar_list(self, ctx: ExprParser.Var_listContext):
        if ctx.var():
            ctx.code = ctx.var().code
        if ctx.var_list():
            ctx.code = ""
            for c in ctx.children:
                ctx.code += c.code()
    # Enter a parse tree produced by ExprParser#var.

    def enterVar(self, ctx: ExprParser.VarContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#var.

    def exitVar(self, ctx: ExprParser.VarContext):
        if len(ctx.children) == 1:
            ctx.code = ctx.IDENTIFIER().code
        else:
            ctx.code = ctx.getChild(2).code
            self.symbol_table.add(ctx.getChild(0).getText() , "m[top-1]")
    # Enter a parse tree produced by ExprParser#expression.

    def enterExpression(self, ctx: ExprParser.ExpressionContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#expression.

    def exitExpression(self, ctx: ExprParser.ExpressionContext):
        ctx.code = ctx.getChild(0).code

    # Enter a parse tree produced by ExprParser#orExp.

    def enterOrExp(self, ctx: ExprParser.OrExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#orExp.

    def exitOrExp(self, ctx: ExprParser.OrExpContext):
        if len(ctx.children) == 1:
            ctx.code = ctx.getChild(0).code
        else:
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """

    # Enter a parse tree produced by ExprParser#andExp.

    def enterAndExp(self, ctx: ExprParser.AndExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#andExp.

    def exitAndExp(self, ctx: ExprParser.AndExpContext):
        if len(ctx.children) == 1:
            ctx.code = ctx.getChild(0).code
        else:
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """

    # Enter a parse tree produced by ExprParser#equalityExp.

    def enterEqualityExp(self, ctx: ExprParser.EqualityExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#equalityExp.

    def exitEqualityExp(self, ctx: ExprParser.EqualityExpContext):
        if len(ctx.children) == 1:
            ctx.code = ctx.getChild(0).code
        else:
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """
    # Enter a parse tree produced by ExprParser#relationalExp.

    def enterRelationalExp(self, ctx: ExprParser.RelationalExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#relationalExp.

    def exitRelationalExp(self, ctx: ExprParser.RelationalExpContext):
        if len(ctx.children) == 1:
            ctx.code = ctx.getChild(0).code
        else:
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """

    # Enter a parse tree produced by ExprParser#addSubExp.

    def enterAddSubExp(self, ctx: ExprParser.AddSubExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#addSubExp.

    def exitAddSubExp(self, ctx: ExprParser.AddSubExpContext):
        if ctx.addSubExp():
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """       
        else:
            ctx.code = ctx.multiplicativeExp().code

    # Enter a parse tree produced by ExprParser#multiplicativeExp.

    def enterMultiplicativeExp(self, ctx: ExprParser.MultiplicativeExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#multiplicativeExp.

    def exitMultiplicativeExp(self, ctx: ExprParser.MultiplicativeExpContext):
        if ctx.multiplicativeExp():
            operator = ctx.getChild(1).getText()
            oprand1_code = ctx.getChild(0).code
            oprand2_code = ctx.getChild(2).code
            ctx.code = f"""
            m[top].d = {oprand2_code} {operator} {oprand1_code} ;
            top++;
            """
            
        else:
            ctx.code = ctx.unaryExp().code

    # Enter a parse tree produced by ExprParser#unaryExp.

    def enterUnaryExp(self, ctx: ExprParser.UnaryExpContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#unaryExp.

    def exitUnaryExp(self, ctx: ExprParser.UnaryExpContext):
        # unaryExp:
        #     primaryExp
        #     | <assoc = right> '-' unaryExp
        #     | <assoc = right> '!' unaryExp;
        if ctx.primaryExp():
            ctx.code = ctx.primaryExp().code
        else: 
            
            ctx.code = ctx.unaryExp().getText()[0] + ctx.unaryExp().code
            
                

    # Enter a parse tree produced by ExprParser#primaryExp.

    def enterPrimaryExp(self, ctx: ExprParser.PrimaryExpContext):
        pass 
          
    

    # TODO : Exit a parse tree produced by ExprParser#primaryExp.

    def exitPrimaryExp(self, ctx: ExprParser.PrimaryExpContext):
        # print(ctx.getText())
        if ctx.number():
            ctx.code = ctx.number().code
        elif ctx.getText() == 'true' or ctx.getText() == 'false':
            ctx.code = ctx.getText()
        elif ctx.IDENTIFIER():
            ident = ctx.IDENTIFIER().getText()
            if (ctx.getText()+" ")[len(ident)] == '(':
                function_name = ident
                # --------------------------------- Function --------------------------------- #
                if ctx.getText()[-1] == ')':
                    # ------------------------------- NO PARAMETER ------------------------------- #


                    label_here = self.labeler.new_label()
                    ctx.code = f"""
                    m[bottom].l = {label_here} ;
                    bottom--;
                    goto {function_name} ;
                    {label_here}:
                    
                    """
                    
                    
                else:
                    parameters_code = ctx.parameters().code
                    # ------------------------------ with parameters ----------------------------- #
                    label_here = self.labeler.new_label()
                    ctx.code = f"""
                    m[bottom].l = {label_here} ;
                    bottom--;
                    {parameters_code}
                    goto {function_name} ;
                    {label_here}:
                    
                    """
            else:
                # --------------------------------- IDentifier -------------------------------- #
                ctx.code = f"m[top].d={self.symbol_table.get(ctx.getText())} ; top++ ;"

                    
        
        else :
            # (expression)
            ctx.code = ctx.getChild(1).code
            # ctx.code = "will come later "
            pass

    # Enter a parse tree produced by ExprParser#number.
    def enterNumber(self, ctx: ExprParser.NumberContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#number.

    def exitNumber(self, ctx: ExprParser.NumberContext):
        if ctx.INTEGER():
            ctx.code = f"m[top].i = {ctx.getText()} ; top++ ;"
            
        if ctx.DOUBLE():
            ctx.code = f"m[top].d = {ctx.getText()} ; top++ ; "

    # Enter a parse tree produced by ExprParser#parameters.

    def enterParameters(self, ctx: ExprParser.ParametersContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#parameters.

    def exitParameters(self, ctx: ExprParser.ParametersContext):
        if len(ctx.children) == 1:
            # yek expression 
            ctx.code = ctx.getChild(0).code
        else:
            ctx.code = ""
            for c in ctx.children:
                if c.getText() != ',':
                    ctx.code += c.code

    # Enter a parse tree produced by ExprParser#empty.

    def enterEmpty(self, ctx: ExprParser.EmptyContext):
        pass

    # TODO : Exit a parse tree produced by ExprParser#empty.

    def exitEmpty(self, ctx: ExprParser.EmptyContext):
        pass


del ExprParser
