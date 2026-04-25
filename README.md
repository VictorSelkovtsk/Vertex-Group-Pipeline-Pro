#  Vertex Group Pipeline Pro

Ferramenta para acelerar e organizar o workflow de Vertex Groups no Blender.

Focada em rigs complexos, elimina tarefas repetitivas de weight paint, cleanup e preparação para export.

---

##  Problema

Trabalhar com vertex groups manualmente não escala:

- Grupos desorganizados  
- Pesos inconsistentes  
- Muito tempo perdido navegando  
- Alto risco de erro humano  

---

## Solução

Um pipeline direto:

```
Select Bones → Lock → Merge → Clean
```

Sem ficar caçando grupo por grupo.

---

##  Features

- 🔒 **Lock por seleção de bones**  
  Detecta automaticamente vertex groups com base nos bones selecionados (com hierarquia)

- 🧬 **Merge de grupos travados**  
  Combina múltiplos grupos em um único com soma de pesos

- 🧩 **Suporte a múltiplas meshes**  
  Funciona em todos os objetos selecionados

- 👁 **Preview rápido**  
  Mostra quantos grupos serão afetados antes do merge

- ⚖️ **Normalização opcional**  
  Corrige pesos automaticamente

- 🧹 **Cleanup instantâneo**  
  Destrava todos os grupos com um clique

---

## ⚙️ Workflow

1. Selecione os bones  
2. Execute **Lock**  
3. (Opcional) Use **Preview**  
4. Execute **Merge**  
5. Normalize (opcional)  
6. Cleanup  

---

## Use Cases

- Otimização de rigs para jogos  
- Redução de complexidade de personagens  
- Correção rápida de weight paint  
- Preparação para export (Unity, Unreal, etc.)

---

## 🧩 Compatibilidade
- Blender 2.79
- Blender 3.6+

---

## 💡 Objetivo

Ser uma ferramenta **simples, rápida e funcional** para manipulação de vertex groups — sem fricção e sem interface desnecessária.

---

## 📌 Roadmap

- [ ] UI com ícones e collapsible panels  
- [ ] Preview visual em viewport  
- [ ] Auto cleanup inteligente  
- [ ] Suporte avançado para rigs complexos  
