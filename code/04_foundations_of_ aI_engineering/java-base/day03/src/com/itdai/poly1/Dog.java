package com.itdai.poly1;

public class Dog extends Animal{
    @Override
    public void eat() {
        //几岁的？叫什么名字的狗？吃骨头
        System.out.println("几岁的？叫什么名字的狗？吃骨头"+getAge()+"岁"+getName());
    }

    public Dog() {
    }

    public Dog(String name, int age) {
        super(name, age);
    }

    @Override
    public String toString() {
        return "Dog{}" + super.toString();
    }
}
