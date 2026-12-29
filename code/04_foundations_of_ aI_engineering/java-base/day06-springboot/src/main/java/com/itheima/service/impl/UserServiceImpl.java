package com.itheima.service.impl;

import com.itheima.dao.UserDao;
import com.itheima.dao.impl.UserDaoImpl;
import com.itheima.pojo.User;

import java.util.List;
import com.itheima.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;

@Service
public class UserServiceImpl implements UserService {

    @Autowired
    private UserDao userDao;
    public List<User> getUsers() {
        System.out.println("进入service层开始进行业务逻辑的处理~");
        System.out.println("调用dao层完成表数据的查询~");
        List<User> result = userDao.getUsers();
        System.out.println("将dao层查询的数据,返回给controller层");
        return result;
    }
}
