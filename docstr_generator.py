import ast
import os

class DocstringGenerator(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        # Skip if docstring already exists
        if ast.get_docstring(node):
            return node

        func_name = node.name
        print(func_name)

        # Skip if function in init
        if 'init' in func_name:
            return node

        # Find function name and set its type
        node_name_list = func_name.split("_")
        suffix = ""
        if func_name.startswith("__"):
            suffix = " (protected)"
        elif func_name.startswith('_'):
            suffix = ' (private)'

        words = [p.capitalize() for p in node_name_list if p]
        summary = "\n" + "\t\t" + " ".join(words) + suffix + "\n"

        # Find parameters (exclude self)
        args_section = ""
        for arg in node.args.args:
            if arg.arg == "self":
                continue
            arg_name = arg.arg
            val = ' '.join(arg_name.split('_'))
            if hasattr(arg.annotation, "id"):
                arg_name += " (" + arg.annotation.id + ")"
            args_section += f"\t\t\t{arg_name}: {val}.\n"

        # Find return parameter
        ret_id = None
        for n in ast.walk(node):
            if isinstance(n, ast.Return) and n.value is not None and hasattr(n.value, 'id'):
                ret_id = n.value.id
                break

        returns_section = ""
        if ret_id:
            returns_section = "\n\t\tReturns:\n"
            ret_val = ' '.join(ret_id.split('_'))
            if hasattr(node.returns, "id"):
                ret_type = node.returns.id
                ret_id += " (" + ret_type + ")"
            returns_section += f"\t\t\t{ret_id}: {ret_val}"

        # Final docstring
        docstring = f"""{summary}{args_section.rstrip()}{returns_section}\n\t\t"""

        node.body.insert(
            0,
            ast.Expr(value=ast.Constant(value=docstring))
        )

        return node


def process_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())

    tree = DocstringGenerator().visit(tree)
    ast.fix_missing_locations(tree)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(ast.unparse(tree))


def process_project(root_dir):
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith(".py"):
                process_file(os.path.join(root, file))



if __name__ == "__main__":
    # process_project("TEMP")
    process_project("Test_Libs\\Config_Reader")