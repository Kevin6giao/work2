#include "../include/vmp_model.h"

/*
 * 先纠正一个最重要的概念：
 *
 * 本样本没有把 MainActivity.onCreate 的每条 smali 单独编译成一段专属 C/C++
 * 机器码。真实产物是：
 *
 *   1. onCreate 的 class_data 被改成 native、code_off=0；
 *   2. 原 code_item 放在 DEX 隐藏位置，40 个 code unit 被编码；
 *   3. SO 中放一套所有方法共用的 VM handler；
 *   4. 每个方法只生成一个很薄的 JNI thunk，方法身份由 thunk 地址表达；
 *   5. handler 通过 JNI 完成 invoke、field、type 等 Java 语义。
 *
 * 所以本文件不是“壳里真实存在的 onCreate C 函数”，而是把通用 handler 对本方法
 * 的实际执行效果展开后，得到的等价 C/JNI 伪代码。它最适合回答“这段 smali 到 SO
 * 之后实际上做了什么”。
 */

/* Java 源语义：
 *
 * protected void onCreate(Bundle bundle) {
 *     StubApp.mark();
 *     super.onCreate(bundle);
 *     setContentView(R.layout.activity_main);
 *     this.editTextInput = (EditText)findViewById(R.id.editTextInput);
 *     Button button = (Button)findViewById(R.id.buttonTest);
 *     this.buttonTest = button;
 *     button.setOnClickListener(new MainActivity.1(this));
 * }
 */

void oncreate_expanded_as_readable_c(JniRuntime *jni,
                                     jobject main_activity_this,
                                     jobject bundle) {
    JValueLike args[2];

    /*
     * PC 0: invoke-static {}, StubApp.mark()V
     * VM opcode 0x9B -> invoke 公共核心 sub_7F068 -> CallStaticVoid 类路径。
     */
    jni->call_static_void(jni, METHOD_STUBAPP_MARK, NULL, 0);

    /*
     * PC 3: invoke-super {v1,v2}, Activity.onCreate(Bundle)V
     * receiver 不放进 jvalue 参数数组；它单独作为 JNI receiver。
     * 必须走 nonvirtual/super 路径，不能走 virtual，否则可能重新分派回当前 native
     * onCreate，造成递归。
     */
    args[0].l = bundle;
    jni->call_nonvirtual_void(jni,
                              main_activity_this,
                              METHOD_ACTIVITY_ON_CREATE,
                              args, 1);

    /* PC 6: sget v2, R.layout.activity_main */
    int32_t activity_main =
        jni->get_static_int_field(jni, FIELD_R_LAYOUT_ACTIVITY_MAIN);

    /* PC 8: invoke-virtual {v1,v2}, setContentView(I)V */
    args[0].i = activity_main;
    jni->call_virtual_void(jni,
                           main_activity_this,
                           METHOD_MAIN_SET_CONTENT_VIEW,
                           args, 1);

    /* PC 11: sget v2, R.id.editTextInput */
    int32_t edit_text_id =
        jni->get_static_int_field(jni, FIELD_R_ID_EDIT_TEXT_INPUT);

    /* PC 13 + 16: findViewById，然后 move-result-object v2 */
    args[0].i = edit_text_id;
    jobject edit_text = jni->call_virtual_object(
        jni, main_activity_this, METHOD_MAIN_FIND_VIEW_BY_ID, args, 1);

    /* PC 17: check-cast v2, EditText */
    edit_text = jni->check_cast(jni, edit_text, TYPE_EDIT_TEXT);

    /* PC 19: iput-object v2,v1, MainActivity.editTextInput */
    jni->set_object_field(jni,
                          main_activity_this,
                          FIELD_MAIN_EDIT_TEXT_INPUT,
                          edit_text);

    /* PC 21: sget v2, R.id.buttonTest */
    int32_t button_id =
        jni->get_static_int_field(jni, FIELD_R_ID_BUTTON_TEST);

    /* PC 23 + 26: findViewById，然后 move-result-object v2 */
    args[0].i = button_id;
    jobject button = jni->call_virtual_object(
        jni, main_activity_this, METHOD_MAIN_FIND_VIEW_BY_ID, args, 1);

    /* PC 27: check-cast v2, Button */
    button = jni->check_cast(jni, button, TYPE_BUTTON);

    /* PC 29: iput-object v2,v1, MainActivity.buttonTest */
    jni->set_object_field(jni,
                          main_activity_this,
                          FIELD_MAIN_BUTTON_TEST,
                          button);

    /* PC 31: new-instance v0, MainActivity$1 */
    jobject listener = jni->alloc_object(jni, TYPE_MAIN_ACTIVITY_1);

    /*
     * PC 33: invoke-direct {v0,v1}, MainActivity$1.<init>(MainActivity)V
     * 构造器 receiver=listener，唯一 Java 形参是外部 MainActivity this。
     */
    args[0].l = main_activity_this;
    jni->call_nonvirtual_void(jni,
                              listener,
                              METHOD_MAIN_1_INIT,
                              args, 1);

    /* PC 36: invoke-virtual {v2,v0}, Button.setOnClickListener(...) */
    args[0].l = listener;
    jni->call_virtual_void(jni,
                           button,
                           METHOD_BUTTON_SET_ON_CLICK,
                           args, 1);

    /* PC 39: return-void */
}

