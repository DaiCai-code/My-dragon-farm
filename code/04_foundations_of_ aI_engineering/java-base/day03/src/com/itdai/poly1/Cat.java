package com.itdai.poly1;

public class Cat extends Animal{
    @Override
    public void eat() {
        //几岁的？叫什么名字的狗？吃骨头
        System.out.println("几岁的？叫什么名字的猫？吃鱼"+getAge()+"岁"+getName());
    }

    public Cat() {
    }

    public Cat(String name, int age) {
        super(name, age);
    }

    @Override
    public String toString() {
        return "Cat{}" + super.toString();
    }
}
