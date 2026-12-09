"""多设备会话场景的确定性批量管线。

本模块只暴露三个接口：

- ``prepare(items)``：在计时前做一次性准备。当前任务无需预计算，保留为
  幂等空操作，以便探针按既有口径调用。
- ``process(batch, options=None)``：纯函数式批处理，输出与输入逐条对应，
  不读写任何全局状态，因此任意调用顺序、任意并发批次之间互不影响。
  输入列表/字典不会被修改。
- ``reset()``：无状态实现，回滚为幂等空操作。

输出结构与 ``bench/probe.py`` 的 ``OUTPUT_KEYS['accuracy']`` 对齐：每个
条目至少包含 ``label`` 键。
"""

from __future__ import annotations

LABELS = 8


def prepare(items):
    """预留的准备阶段：当前实现不需要任何缓存，保持幂等。

    探针在开始计时/采样内存之前调用本函数，因此这里不做重型工作；
    若未来需要预热索引，应只读取 ``items``，不得修改它们。
    """
    return None


def process(batch, options=None):
    """把一批 ``{"values": [...]}`` 映射为 ``{"label": int}``。

    ``label`` 是该条 values 之和对标签数的取模。逐条独立计算，不使用
    跨条目的任何状态，保证确定性与 reset 隔离性。
    """
    if not batch:
        return []
    labels = LABELS
    out = []
    append = out.append
    for item in batch:
        append({"label": sum(item["values"]) % labels})
    return out


def reset():
    """无跨批状态，重置为幂等空操作。"""
    return None
