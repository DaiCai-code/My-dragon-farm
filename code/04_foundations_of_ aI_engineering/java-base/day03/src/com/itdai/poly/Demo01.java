package com.itdai.poly;

/**
 多态的语法:
    父类类型  变量名 = new 子类对象();
 多态的特点:
    1. 多态只能在子父类出现, 如果一个类没有父类,不能使用多态语法
    2. 使用父类类型接收子类对象之后,将来调用方法时,如果子类对该方法有重写,运行的是子类的重写逻辑
    3. 如果父类中没有定义该方法, 不能使用父类的类型变量调用该方法
 */
public class Demo01 {
    public static void main(String[] args) {

        Cat c = new Cat();
        System.out.println(c);

        //使用父类的类型变量/引用  接收  子类的对象
        Animal a = new Cat();
        a.eat();

        Animal a2 = new Dog();
        a2.eat();
        //父类中没有定义该方法,编译报错
        //a2.lookHouse();

        //Pig类不是Animal的子类,所以不能使用多态接收
        //Animal a3 = new Pig();
    }
}
