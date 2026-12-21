// uuid: 1a07ada6-1e75-4fae-920e-7c44e3a3b6ed

// server.cpp

#include "headers.h"

#include <unistd.h>  // close read write
#include <fcntl.h>  // fcntl F_GETFL F_SETFL O_NONBLOCK
#include <sys/socket.h>  // socket bind listen setsockopt AF_INET SOCK_STREAM
#include <netinet/in.h>  // sockaddr_in INADDR_ANY
#include <arpa/inet.h>  // htons
#include <sys/event.h>  // kqueue kevent EVFILT_READ EV_ADD

namespace // === compiling unit namespace start
{

constexpr int PORT = 8888;
constexpr int MAX_EVENTS = 64;

int make_socket_non_blocking(int sfd) {
    int flags = fcntl(sfd, F_GETFL, 0);
    return fcntl(sfd, F_SETFL, flags | O_NONBLOCK);
}

} // === compiling unit namespace end

void socket_server_main()
{
    int listen_fd = socket(AF_INET, SOCK_STREAM, 0);

    if (listen_fd < 0)
    {
        perror("socket");
        return;
    }

    int opt = 1;
    setsockopt(listen_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    sockaddr_in server_addr {};
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(PORT);

    if (::bind(listen_fd, (sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        perror("bind");
        return;
    }

    if (listen(listen_fd, SOMAXCONN) < 0) {
        perror("listen");
        return;
    }

    make_socket_non_blocking(listen_fd);

    int kq = kqueue();
    if (kq == -1)
    {
        perror("kqueue");
        return;
    }

    struct kevent change;

    EV_SET(&change, listen_fd, EVFILT_READ, EV_ADD, 0, 0, NULL);
    if (kevent(kq, &change, 1, NULL, 0, NULL) == -1)
    {
        perror("kevent register listen_fd");
        return;
    }

    std::cout << "Server listening on port " << PORT << std::endl;

    std::vector<struct kevent> events(MAX_EVENTS);

    while (true)
    {
        int nev = kevent(kq, NULL, 0, events.data(), MAX_EVENTS, NULL);
        if (nev == -1) {
            perror("kevent");
            break;
        }

        for (int i = 0; i < nev; ++i) {
            int fd = events[i].ident;

            if (fd == listen_fd) {
                // Accept new client
                sockaddr_in client_addr {};
                socklen_t client_len = sizeof(client_addr);
                int client_fd = accept(listen_fd, (sockaddr*)&client_addr, &client_len);
                if (client_fd < 0) {
                    perror("accept");
                    continue;
                }

                make_socket_non_blocking(client_fd);
                EV_SET(&change, client_fd, EVFILT_READ, EV_ADD, 0, 0, NULL);
                kevent(kq, &change, 1, NULL, 0, NULL);
                std::cout << "Accepted new client: fd " << client_fd << std::endl;
            } else if (events[i].filter == EVFILT_READ) {
                char buffer[1024];
                ssize_t n = read(fd, buffer, sizeof(buffer));
                if (n <= 0) {
                    std::cout << "Client disconnected: fd " << fd << std::endl;
                    close(fd);
                } else {
                    buffer[n] = '\0';
                    std::cout << "Received from client " << fd << ": " << buffer << std::endl;
                }
            }
        }
    }

    close(listen_fd);
}

