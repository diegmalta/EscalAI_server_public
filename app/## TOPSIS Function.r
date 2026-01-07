## TOPSIS Function
fn_topsis <- function(decision = NULL, weights = NULL, impacts = NULL) {

  weights <- weights/sum(weights)

  N <- apply(decision, 2, \(x) x/sqrt(sum(x^2)))

  V <- N %*% diag(weights)
  #TODO: np.dot(N, np.diag(weights)) -> python

  u <-
    as.integer(impacts == "+") * apply(V, 2, max) +
    as.integer(impacts == "-") * apply(V, 2, min)

  l <-
    as.integer(impacts == "-") * apply(V, 2, max) +
    as.integer(impacts == "+") * apply(V, 2, min)


  du <- apply(V, 1, \(x) sqrt(sum((x - u)^2)))

  dl <- apply(V, 1, \(x) sqrt(sum((x - l)^2)))

  score <- dl/(dl + du)

  return(data.frame(alt.row = 1:nrow(decision),
                    score   = score           ,
                    rank    = rank(-score)    ))
}
