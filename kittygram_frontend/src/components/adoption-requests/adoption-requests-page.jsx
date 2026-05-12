import React from "react";
import { useHistory } from "react-router-dom";
import { UserContext } from "../../utils/context";
import {
  getAdoptionRequests,          // <-- добавьте
  getMyAdoptionRequests,
  getPendingAdoptionRequests,
  approveAdoptionRequest,
  rejectAdoptionRequest
} from "../../utils/api";
import { AdoptionRequestCard } from "./adoption-request-card";
import returnIcon from "../../images/left.svg";
import { ButtonSecondary } from "../ui/button-secondary/button-secondary";
import styles from "./adoption-requests-page.module.css";

export const AdoptionRequestsPage = ({ extraClass = "" }) => {
  const [requests, setRequests] = React.useState([]);
  const [isLoading, setIsLoading] = React.useState(true);
  const [user] = React.useContext(UserContext);
  const history = useHistory();
  
  const isAdmin = user.is_staff || user.is_superuser;
  
  React.useEffect(() => {
    const fetchRequests = getAdoptionRequests(); // <-- вот здесь замена
  
    fetchRequests
      .then((data) => {
        setRequests(Array.isArray(data) ? data : data.results || []);
        setIsLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setIsLoading(false);
      });
  }, []);
  
  const handleApprove = (requestId) => {
    const comment = prompt("Введите комментарий (необязательно):");
    approveAdoptionRequest(requestId, comment || "")
      .then(() => {
        setRequests(requests.filter(r => r.id !== requestId));
      })
      .catch((err) => {
        alert("Ошибка при одобрении заявки");
      });
  };
  
  const handleReject = (requestId) => {
    const comment = prompt("Введите причину отказа (необязательно):");
    rejectAdoptionRequest(requestId, comment || "")
      .then(() => {
        setRequests(requests.filter(r => r.id !== requestId));
      })
      .catch((err) => {
        alert("Ошибка при отклонении заявки");
      });
  };
  
  const handleReturn = () => {
    history.goBack();
  };
  
  return (
    <div className={`${styles.content} ${extraClass}`}>
      <ButtonSecondary
        extraClass={styles.return_btn}
        icon={returnIcon}
        onClick={handleReturn}
      />
      <h2 className={`text text_type_h2 text_color_primary mt-25 mb-20`}>
        {isAdmin ? "Заявки на рассмотрении" : "Мои заявки"}
      </h2>
      
      {isLoading ? (
        <p className="text text_type_medium-16 text_color_secondary">
          Загрузка...
        </p>
      ) : requests.length === 0 ? (
        <p className="text text_type_medium-16 text_color_secondary">
          {isAdmin 
            ? "Нет заявок на рассмотрении" 
            : "У вас пока нет заявок"}
        </p>
      ) : (
        <div className={styles.requests_list}>
          {requests.map((request) => (
            <AdoptionRequestCard
              key={request.id}
              request={request}
              onApprove={handleApprove}
              onReject={handleReject}
            />
          ))}
        </div>
      )}
    </div>
  );
};