package com.itdai.interface1;

/**
 注意事项:
    1. 类和接口之间不再是继承关系,而是实现关系,implements
        ClassA implements InterfaceA ： ClassA称为 实现类，不能叫子类   InterfaceA不能叫父类，而是接口
        接口中的内容，可以被实现类继承
    2.一个类可以实现多个接口
    3.类实现了多个接口，接口中的所有抽象方法都必须重写（如果不重写，可以将当前类定义为抽象类）
    4.接口中不能定义构造方法
 */
public class ClassA implements InterfaceA,InterfaceB{

    @Override
    public void show(){
        System.out.println("重写接口的方法");
    }

    @Override
    public void show2(){
        System.out.println("重写接口B的方法");
    }
}
