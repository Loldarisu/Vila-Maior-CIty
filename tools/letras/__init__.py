"""Letras usadas para desenhar placas e sinais, iguais em Windows e Linux: letras.F('LiberationSans-Bold')"""
import os
def F(nome): return os.path.join(os.path.dirname(os.path.abspath(__file__)), nome + '.ttf')
