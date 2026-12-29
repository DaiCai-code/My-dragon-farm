package com.itdai.power;

public class ClassA {

    //public: 可以在本类直接使用   本包的其他类可以直接使用   其他包的子类可以直接使用  其他包的无关类可以直接使用
    public String name;
    //protected: 可以在本类直接使用   本包的其他类可以直接使用   其他包的子类可以直接使用
    protected int age;
    //default: 可以在本类直接使用   本包的其他类可以直接使用
    String hobby;
    //private: 可以在本类直接使用
    private String gender;


    //通过不同修饰符修饰方法，访问的范围和属性相同
    public void method1(){
        System.out.println("method1");
    }

    protected void method2(){
        System.out.println("method2");
    }

    void method3(){
        System.out.println("method3");
    }


    private void method4(){
        System.out.println("method4");
    }


    public void use(){
        method1();
        method2();
        method3();
        method4();
    }
}
