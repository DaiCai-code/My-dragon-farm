package com.itdai.abstract1;

public class Cat extends Animal{



    public Cat(){

    }

    public Cat(String name, int age){
        super(name,age);
    }

    //可以定义抽象方法
    //抽象方法： 只有方法声明，没有实现逻辑
    @Override
    public void sleep(){
        System.out.println("猫睡觉");
    }
}
