// uuid: 5aae7ac7-c944-425b-8592-d3059de18802

#include "headers.h"

namespace // === compiling unit namespace start
{

    struct Node {
        Node(Node *l , Node * r) {
            left = l;
            right = r;
        }
        Node *left;
        Node *right;
    };

    class  Tree
    {
        private:
        std::recursive_mutex mtx;
        public:
        void process(Node *node)
        {
            cout << node << endl;
            std::lock_guard<std::recursive_mutex> lock(mtx);
            if(!node) return;

            process(node->left);
            process(node->right);
        }
    };

} // === compiling unit namespace end

void recursive_mutex_recursive_call_main()
{
    Node l(nullptr, nullptr);
    Node r(nullptr, nullptr);
    Node n(&l, &r);
    Tree t;
    t.process(&n);
}
