package com.itdai.homework.work3;

public class Test {
    public static void main(String[] args) {
        Dog dog = new Dog();
        dog.age = 1;
        dog.kind = "Golden Retriever";
        dog.name = "Buddy";
        System.out.println(dog.age + " " + dog.kind + " " + dog.name);

        Cat cat = new Cat();
        cat.age = 2;
        cat.color = "Black";
        cat.name = "Whiskers";
        System.out.println(cat.age + " " + cat.color + " " + cat.name);
    }
}
