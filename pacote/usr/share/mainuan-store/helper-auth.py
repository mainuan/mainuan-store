#!/usr/bin/python3
"""Mainuan Store - helper com palavra-passe.

Mesmo programa que helper.py, mas iniciado por este caminho: não está na regra polkit da loja, por isso
o pkexec pede a palavra-passe de administrador. Só assim o helper aceita instalar, remover e atualizar
aplicações (APT, Flatpak e DEB). Uma sessão (helper-auth.py serve) serve um lote inteiro de operações.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import helper  # noqa: E402

if __name__ == "__main__":
    sys.exit(helper.main())
