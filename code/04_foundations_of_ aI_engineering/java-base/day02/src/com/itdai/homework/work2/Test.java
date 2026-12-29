package com.itdai.homework.work2;

public class Test {
    public static void main(String[] args) {
        Book book = new Book();
        book.setBookName("钢铁是怎样炼成的");
        book.setBookPrice(100);
        Book book2 = new Book("Java编程思想", 100);

        System.out.println(book.getBookName() + " " + book.getBookPrice());
        System.out.println(book2.getBookName() + " " + book2.getBookPrice());


    }
}
