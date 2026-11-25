# `onCreate`：Java、smali、VM handler、C/JNI 逐行对照

## 完整还原 smali

```smali
.method protected onCreate(Landroid/os/Bundle;)V
    .registers 3

    invoke-static {}, Lcom/stub/StubApp;->mark()V

    invoke-super {v1, v2}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    sget v2, Lcom/dev/demo/R$layout;->activity_main:I
    invoke-virtual {v1, v2}, Lcom/dev/demo/MainActivity;->setContentView(I)V

    sget v2, Lcom/dev/demo/R$id;->editTextInput:I
    invoke-virtual {v1, v2}, Lcom/dev/demo/MainActivity;->findViewById(I)Landroid/view/View;
    move-result-object v2
    check-cast v2, Landroid/widget/EditText;
    iput-object v2, v1, Lcom/dev/demo/MainActivity;->editTextInput:Landroid/widget/EditText;

    sget v2, Lcom/dev/demo/R$id;->buttonTest:I
    invoke-virtual {v1, v2}, Lcom/dev/demo/MainActivity;->findViewById(I)Landroid/view/View;
    move-result-object v2
    check-cast v2, Landroid/widget/Button;
    iput-object v2, v1, Lcom/dev/demo/MainActivity;->buttonTest:Landroid/widget/Button;

    new-instance v0, Lcom/dev/demo/MainActivity$1;
    invoke-direct {v0, v1}, Lcom/dev/demo/MainActivity$1;-><init>(Lcom/dev/demo/MainActivity;)V

    invoke-virtual {v2, v0}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    return-void
.end method
```

## 寄存器初态

```text
registers_size=3
ins_size=2
input_base=3-2=1

v0 = 0
v1 = MainActivity this  （thunk 原 X1）
v2 = Bundle             （thunk 原 X2）
```

## 逐条转换

| PC | smali | VM opcode | DEX 引用 | handler 展开的 C/JNI |
|---:|---|---:|---|---|
| 0 | `invoke-static {}` | `9B` | method 6283 | `call_static_void(mark)` |
| 3 | `invoke-super {v1,v2}` | `DA` | method 269 | `call_nonvirtual_void(v1,onCreate,v2)` |
| 6 | `sget v2` | `A6` | field 816 | `v2.i=GetStaticIntField(activity_main)` |
| 8 | `invoke-virtual {v1,v2}` | `66` | method 1892 | `CallVirtualVoid(v1,setContentView,v2.i)` |
| 11 | `sget v2` | `A6` | field 815 | `v2.i=GetStaticIntField(editTextInput)` |
| 13 | `invoke-virtual {v1,v2}` | `66` | method 1890 | `pending.l=CallVirtualObject(v1,findViewById,v2.i)` |
| 16 | `move-result-object v2` | `17` | - | `putObject(v2,pending.l)` |
| 17 | `check-cast v2` | `4A` | type 153 | `v2.l=CheckCast(v2.l,EditText)` |
| 19 | `iput-object v2,v1` | `8E` | field 793 | `SetObjectField(v1,editTextInput,v2.l)` |
| 21 | `sget v2` | `A6` | field 814 | `v2.i=GetStaticIntField(buttonTest)` |
| 23 | `invoke-virtual {v1,v2}` | `66` | method 1890 | `pending.l=CallVirtualObject(v1,findViewById,v2.i)` |
| 26 | `move-result-object v2` | `17` | - | `putObject(v2,pending.l)` |
| 27 | `check-cast v2` | `4A` | type 152 | `v2.l=CheckCast(v2.l,Button)` |
| 29 | `iput-object v2,v1` | `8E` | field 792 | `SetObjectField(v1,buttonTest,v2.l)` |
| 31 | `new-instance v0` | `D3` | type 474 | `v0.l=AllocObject(MainActivity$1)` |
| 33 | `invoke-direct {v0,v1}` | `31` | method 1885 | `CallNonvirtualVoid(v0,<init>,v1)` |
| 36 | `invoke-virtual {v2,v0}` | `66` | method 624 | `CallVirtualVoid(v2,setOnClickListener,v0)` |
| 39 | `return-void` | `59` | - | `returned=1; return_bits=0` |

## 为什么 `move-result-object` 单独存在

真实 invoke handler 是所有返回类型共用的，调用结束后先把返回值放进 pending result：

```c
vm->pending.value.l = CallVirtualObject(...);
vm->pending.shorty_type = 'L';
vm->pending.valid = 1;
```

下一条 `move-result-object` 再写目标寄存器：

```c
vmp_frame_put_object(frame, 2, vm->pending.value.l);
vm->pending.valid = 0;
```

这保留了 Dalvik 的真实两指令语义。直接 C 展开时可以合并为一个赋值，但 handler 模型中不能省略。

## 最终可读 C

完整代码见：

```text
../src/05_oncreate_c_equivalent.c
```

它相当于把上表全部 handler 内联、消除 vreg 和 pending result 后的结果。
