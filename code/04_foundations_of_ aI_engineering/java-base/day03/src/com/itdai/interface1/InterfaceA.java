package com.itdai.interface1;

/**
 接口的定义格式：  interface 代替 class
 接口的特点：
       1. 没有属性，只可以定义常量：public static final
       2. 接口不能定义构造方法
       3. 接口不能定义普通方法，只可以定义抽象方法，默认使用public abstract修饰
       4. 接口不能创建对象
 */
public interface InterfaceA {

    //接口中定义的属性：默认使用public static final 修饰： 静态、 常量
    /*public static final*/ String name = "张三";

//    接口中不能定义构造方法
//    public InterfaceA(){
//
//    }

//    public InterfaceA(String name){
//        this.name = name;
//    }

    // 接口中不能定义普通方法，可以定义抽象方法
    /*public abstract*/  void show();
}
