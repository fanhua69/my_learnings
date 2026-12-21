
import re

def  checkword(filename: str, top_n: int)->dict[str,int]:
    wordcounter = {}

    try:
        with open(filename) as f:
            for line in f:
                l =[ x for x in re.split(r"[ ,\n]", line) if x]
                for w in l:
                    wordcounter[w] = wordcounter.get(w, 0) + 1

    except FileNotFoundError:
        print("File not found")
        return {}   
    
    except Exception as e:
        print(f"An error occurred: {e}")
        return {}
    
    else:
        pass
    
    finally:
        pass


    sorted_words = sorted(wordcounter.items(), key = lambda x : x[1], reverse = True)
    r = dict()
    for i in range(0, min(top_n, sorted_words.__len__())):
        r[sorted_words[i][0]] = sorted_words[i][1]
    
    r = sorted_words[:top_n]

    return r

filename=input("Enter the file name: ")
d = checkword(filename, 4)
print(d)



