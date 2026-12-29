package com.itdai.enum1;

public class Person {

    private String name;
    private int age;
    //再给该类的属性gender赋值的时候，不能随意给值，需要传递Gender类的对象
    //因为Gender类是一个枚举类，所以再给属性赋值的时候，只能使用该枚举类提供的枚举项赋值
    //枚举类中提供有哪些枚举项，就只能使用哪些
    //所以gender的赋值起到统一的规范作用
    private Gender gender;  //Gender gender = Gender.MAN

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    public Gender getGender() {
        return gender;
    }

    public void setGender(Gender gender) {
        this.gender = gender;
    }

    public Person(){}

    public Person(String name, Gender gender, int age) {
        this.name = name;
        this.gender = gender;
        this.age = age;
    }

    @Override
    public String toString() {
        return "Person{" +
                "name='" + name + '\'' +
                ", age=" + age +
                ", gender=" + gender +
                '}';
    }
}
