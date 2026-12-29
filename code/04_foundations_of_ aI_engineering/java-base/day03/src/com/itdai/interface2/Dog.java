package com.itdai.interface2;

// 类型再继承父类的同时,可以实现其他接口
public class Dog extends Animal implements Swim{

    public Dog() {
    }

    public Dog(String breed, String color) {
        super(breed, color);
    }

    @Override
    public void swim(){
        System.out.println("狗刨");
    }


}
