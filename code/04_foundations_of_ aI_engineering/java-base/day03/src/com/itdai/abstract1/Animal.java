package com.itdai.abstract1;


/**
 抽象类： 用abstract关键字定义的类
 抽象方法：抽象方法： 只有方法声明，没有实现逻辑  需要使用 abstract 修饰
 特点： 1.抽象类中可以定义属性
       2.抽象类可以定义构造方法
       3.抽象类可以定义普通方法
       4.抽象类可以定义抽象方法
 */
public abstract class Animal {

    private String name;
    private int age;

    public Animal(){
    }

    public Animal(String name, int age){
        this.name = name;
        this.age = age;
    }

    public void eat(){
        System.out.println("动物吃饭");
    }

    //可以定义抽象方法
    //抽象方法： 只有方法声明，没有实现逻辑
    public abstract void sleep();


}
